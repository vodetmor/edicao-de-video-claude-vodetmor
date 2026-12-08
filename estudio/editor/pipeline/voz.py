"""Trata a voz de gravação caseira (microfone baixo, chiado, zumbido de tomada) medindo antes de mexer.

Uso:
  python voz.py <entrada> <saida>          trata e grava (vídeo: imagem copiada sem recomprimir; .wav/.mp3: só áudio)
  python voz.py <entrada> --medir          só mede e mostra a cadeia que seria usada
  opções: --alvo -14 (LUFS)  --grave 80 (corte de grave em Hz; voz feminina aguda: 100)

O que mede (janelas de 50 ms): nível da voz (percentil 90), piso de ruído (percentil 10), distância entre os
dois (SNR) e zumbido de 50/60 Hz nas pausas. A cadeia sai da medida, na ordem:
  corta grave -> tira zumbido (se houver) -> ganho até a voz ficar em -22 dBFS -> redutor de ruído (força pelo SNR)
  -> equaliza (menos "caixa" em 250 Hz, mais presença em 3,5 kHz, brilho só se o ruído deixar) -> de-esser
  -> compressor 3:1 -> loudnorm em duas passadas (-14 LUFS, linear) -> limitador em -1 dBTP.
montar.py usa a mesma cadeia com `--voz auto`.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 16000


def _pcm(src: str) -> np.ndarray:
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True)
    if r.returncode or not r.stdout:
        sys.exit("não consegui ler o áudio: " + r.stderr.decode("utf-8", "replace")[-300:])
    return np.frombuffer(r.stdout, dtype=np.float32)


def _db(x: float) -> float:
    return float(20 * np.log10(max(x, 1e-9)))


def medir(src: str) -> dict:
    x = _pcm(src)
    n = SR // 20
    q = x[: len(x) // n * n].reshape(-1, n)
    rms = np.sqrt((q.astype(np.float64) ** 2).mean(axis=1))
    voz, piso = _db(np.percentile(rms, 90)), _db(np.percentile(rms, 10))
    # zumbido: espectro das janelas mais quietas; pico em 50/60 Hz bem acima da vizinhança
    quietas = q[rms <= np.percentile(rms, 15)]
    zumbido = 0
    if len(quietas) >= 20:
        s = quietas[: len(quietas) // 20 * 20].reshape(-1, n * 20)  # blocos de 1 s = resolução de 1 Hz
        esp = np.abs(np.fft.rfft(s * np.hanning(s.shape[1]), axis=1)).mean(axis=0)
        for f in (50, 60):
            viz = np.median(np.concatenate([esp[f - 12:f - 3], esp[f + 4:f + 13]]))
            if esp[f - 1:f + 2].max() > 8 * viz:
                zumbido = f
    return {"voz_db": round(voz, 1), "piso_db": round(piso, 1), "snr_db": round(voz - piso, 1),
            "pico_db": round(_db(float(np.abs(x).max())), 1), "zumbido_hz": zumbido, "duracao_s": round(len(x) / SR, 1)}


def cadeia(m: dict, grave: int = 80) -> list[str]:
    """Filtros do ffmpeg, sem o loudnorm final."""
    f = [f"highpass=f={grave}:p=2"]
    if m["zumbido_hz"]:
        z = m["zumbido_hz"]
        f += [f"bandreject=f={z * k}:t=q:w=18" for k in (1, 2, 3)]
    ganho = max(-6.0, min(36.0, -22.0 - m["voz_db"]))
    if abs(ganho) >= 1:
        f.append(f"volume={ganho:.1f}dB")
    snr = m["snr_db"]
    if snr < 40:
        nr = 6 if snr >= 30 else 12 if snr >= 20 else 18
        nf = max(-80.0, min(-20.0, m["piso_db"] + ganho + 2))
        f.append(f"afftdn=nr={nr}:nf={nf:.0f}:tn=0")
    f += ["equalizer=f=250:t=q:w=1.2:g=-2.5", "equalizer=f=3500:t=q:w=1.4:g=3"]
    if snr >= 25:
        f.append("highshelf=f=9000:g=2")  # brilho só quando não vai levantar chiado
    f += ["deesser=i=0.35", "acompressor=threshold=-22dB:ratio=3:attack=6:release=140:makeup=3"]
    return f


def _loud(src: str, filtros: str, alvo: float) -> dict:
    af = (filtros + "," if filtros else "") + f"loudnorm=I={alvo}:TP=-1.5:LRA=9:print_format=json"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-vn", "-af", af, "-f", "null", "-"],
                       capture_output=True)
    txt = r.stderr.decode("utf-8", "replace")
    j = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", txt, re.S)
    if not j:
        sys.exit("loudnorm não devolveu medida: " + txt[-300:])
    return json.loads(j[-1])


def tratar(src: str, dst: str, alvo: float = -14, grave: int = 80) -> dict:
    m = medir(src)
    c = ",".join(cadeia(m, grave))
    p = _loud(src, c, alvo)
    final = (c + f",loudnorm=I={alvo}:TP=-1.5:LRA=9:linear=true:measured_I={p['input_i']}:measured_TP={p['input_tp']}"
             f":measured_LRA={p['input_lra']}:measured_thresh={p['input_thresh']}:offset={p['target_offset']}"
             ",alimiter=limit=-1dB:level=false,aresample=48000")
    ext = Path(dst).suffix.lower()
    if ext in (".wav", ".mp3", ".m4a", ".flac"):
        cod = ["-vn"] + ([] if ext != ".m4a" else ["-c:a", "aac", "-b:a", "192k"])
    else:
        cod = ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", final] + cod + [dst], capture_output=True)
    if r.returncode:
        sys.exit("ffmpeg falhou: " + r.stderr.decode("utf-8", "replace")[-400:])
    antes, depois = _loud(src, "", alvo), _loud(dst, "", alvo)
    return {"antes": dict(m, lufs=float(antes["input_i"]), tp=float(antes["input_tp"])),
            "depois": dict(medir(dst), lufs=float(depois["input_i"]), tp=float(depois["input_tp"])), "cadeia": c}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada")
    ap.add_argument("saida", nargs="?")
    ap.add_argument("--medir", action="store_true")
    ap.add_argument("--alvo", type=float, default=-14)
    ap.add_argument("--grave", type=int, default=80)
    a = ap.parse_args()
    if a.medir or not a.saida:
        m = medir(a.entrada)
        print(json.dumps(m, ensure_ascii=False))
        print("cadeia:", ",".join(cadeia(m, a.grave)))
        return
    r = tratar(a.entrada, a.saida, a.alvo, a.grave)
    for k in ("antes", "depois"):
        d = r[k]
        print(f"{k:7s} voz {d['voz_db']:6.1f} dBFS | piso {d['piso_db']:6.1f} | SNR {d['snr_db']:5.1f} dB | "
              f"{d['lufs']:6.1f} LUFS | pico real {d['tp']:5.1f} dBTP | zumbido {d['zumbido_hz'] or 'não'}")
    print("cadeia:", r["cadeia"])


if __name__ == "__main__":
    main()
