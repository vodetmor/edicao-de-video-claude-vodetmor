# Cinetic Studio (Leon Lin, @Leonxlnx): skill de motion design para agente de código

Salvo em 19/12/2026 a pedido do Vítor ("salva isso, fodástico").

- Post: https://x.com/Yarad_ai/status/2134301102774399208 (@Yarad_ai, em persa, 19/12/2026, 311 likes, 24,7 mil views). Vídeo do post: `videos/Yarad_ai-2134301102774399208-0.mp4` (é o vídeo de lançamento do Cinetic, feito com a própria skill).
- Repositório: https://github.com/Leonxlnx/cinetic (licença MIT). Cópia local sem .git em `repos/cinetic/` (v3, 19/12/2026).
- O que é: skill que, a partir de um brief curto, faz o agente escrever o roteiro, animar, cortar na música, pôr efeitos sonoros e créditos, conferir o export e entregar o filme com o código-fonte editável (base Remotion, "Cinetic 2 Remotion kit"). Tipos: lançamento/anúncio, update de produto, feature demo, artigo visual, motion graphics, UI animada, tipografia cinética, VFX.
- Instalar (NÃO instalado ainda; decisão do Vítor): `npx skills add Leonxlnx/cinetic --skill cinetic-studio`, ou no Claude Code `/plugin marketplace add Leonxlnx/cinetic` e `/plugin install cinetic@cinetic`, ou copiar `repos/cinetic/skills/cinetic-studio` para a pasta de skills. Render local: Python 3.10+ e FFmpeg com libx264.
- Brief de exemplo do README: "Use $cinetic-studio to make a 20-second feature film for our translator. Show how the same invitation changes when you write to a friend instead of a new client. Deliver the movie with music, sound effects, credits and editable source."

## Regras da skill que valem estudar para a nossa base (SKILL.md, leitura rápida)
- Abrir a caixa de efeitos (`references/effects.md`) antes do storyboard; começar já em ação: os 2 primeiros segundos com uma mudança visível e específica do assunto.
- Duração "conquistada": 16 a 22 s para 1 feature, 20 a 28 s para update, 22 a 32 s para lançamento; não esticar a mesma demonstração.
- Padrão aberto: 1920x1080 a 60 fps com música e som; vertical desde o início quando pedido; o filme precisa fazer sentido no mudo.
- Texto: uma frase na língua de quem assiste, quebrada onde a imagem completa a ideia; um lugar só de leitura, linha central, sans serif, tinta de 5 a 8% da altura do quadro; testar no tamanho de celular.
- Ler as palavras sozinhas no ritmo planejado antes de existir filme ("dá para explicar o produto a um amigo?").
- Exemplos para estudar o corte: `repos/cinetic/examples/` (jump, launch, loop).

Status: referência + ferramenta candidata. Próximo passo sugerido: testar num criativo de oferta (ex.: feature demo de app de entregável) e comparar com o nosso motor (`estudio/motor`).
