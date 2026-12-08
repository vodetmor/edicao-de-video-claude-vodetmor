---
name: voz-gravacao-caseira
description: estudio/editor/pipeline/voz.py mede e trata voz de celular (baixa, chiado, zumbido); montar.py --voz auto usa a mesma cadeia
metadata:
  type: reference
---
Criado em 08/12/2026 para as aulas do CAFRAN ([[cafran-idiomas-direcao]]). Antes o editor só tinha passa-alta 70 Hz + compressor + loudnorm (`VOZ` no montar.py), sem redutor de ruído, equalização nem de-esser.
`python estudio/editor/pipeline/voz.py <entrada> --medir` mostra nível da voz, piso, SNR e zumbido; `voz.py <entrada> <saida>` trata e imprime antes/depois; `montar.py <projeto> --voz auto` aplica na base.
Teste (fala sintética de 33 s rebaixada 26 dB, com ruído rosa e zumbido de 60/120 Hz): -46,5 → -14,4 LUFS, SNR 22,1 → 36,2 dB, zumbido detectado e removido, transcrição do Groq igual à do áudio sem tratar. Ainda NÃO testado em gravação real do Paulo.
Limite conhecido: fala sem pausas (menos de ~10% de silêncio) faz o piso medido subir e o redutor entrar mais forte do que precisa.
