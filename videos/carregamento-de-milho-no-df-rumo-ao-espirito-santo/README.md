# Carregando milho no DF rumo ao Espírito Santo

Vídeo longo 16:9, 3min08, OFICIAL 1080p (2 passadas, 8 Mbps, -14 LUFS). Brutos: IMG_2062, 2065, 2066, 2070-2075 (.MOV 568x320) da pasta BRUTO, enviados em 17/12.

## Novo estilo (pedido do Rafa em áudio, 17/12)
- Vídeo simples e natural, cenas curtas, na ordem em que ele gravou (igual ao vídeo de referência da pasta REFERÊNCIA).
- Sem elementos que aparecem quando ele fala algo (cards de objetos, selos, rotas, relógios etc.).
- v3 (Eduarda): globo do mundo girando e parando na localização, sem card de vidro, só onde ele está (Planaltina - DF); percurso animado no mapa Planaltina (DF) → Espírito Santo quando ele fala do destino.
- Prévias no começo com o texto "Ainda nesse vídeo...".
- Legenda simples como na referência: branca com contorno preto, uma linha, sem destaque de palavra.
- Inscreva-se uma vez; mãozinha do Instagram (@rafaelalencar001) uma vez, num trecho sem fala.
- v5 (Eduarda): sem música; Inscreva-se no modelo da referência (joinha + INSCREVA-SE + sininho), pequeno, na altura da legenda; Instagram menor e embaixo; percurso termina em "Espírito Santo" (sem Santa Maria de Jetibá).

Estrutura: prévias 14,7s → vinheta de abertura 8,5s → corpo → vinheta de encerramento 12s (recortada do OFICIAL anterior, já com "Curte e comenta").

## Como refazer
1. Transcrição com faster-whisper (transcricao/p*.json)
2. `scripts/build_base.py` → `scripts/overlay.py INICIO 47 g{k}.mp4` em 4 blocos → `scripts/audio.py` → `scripts/export.sh`
3. Capas: `scripts/upscale.py` (Real-ESRGAN x4plus ONNX) e `scripts/capa.py`
