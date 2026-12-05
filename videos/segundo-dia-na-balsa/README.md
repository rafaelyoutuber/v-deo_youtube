# Segundo dia na balsa

Vídeo longo 16:9, 6min43, OFICIAL 1080p (2 passadas, 8 Mbps, -14 LUFS), 413 MB.
O mp4 passa do limite de 100 MB do GitHub, então ele fica em
`/mnt/project-files/rafa-vlog-caminhao/segundo-dia-na-balsa/` e é subido manualmente na pasta VÍDEO EDITADO do Drive.

Estrutura: gancho 25s (nascer do sol, balsa lotada, pequi, navio, "caminhão dá dinheiro") → vinheta de abertura 8,5s → 8 capítulos → vinheta de encerramento 12s.
Brutos: "parte 1..8.mp4" da pasta VÍDEO BRUTO (partes 3, 4 e 5 são verticais: fundo desfocado).

Estilo pedido pela Eduarda: legendas suaves (Inter SemiBold, branco + palavra ativa em âmbar claro, faixa escura translúcida),
caixas de vidro (glass widgets) pequenas no lado esquerdo, capítulos em vidro no topo esquerdo, efeitos sonoros suaves, nada exagerado.

## Como refazer
1. `scripts/transcribe.py` (faster-whisper large-v3-turbo; precisa de HF_HUB_DISABLE_XET=1 neste ambiente)
2. `scripts/build_base.py` (cortes da `scripts/edl.py` → build/base.mkv + timeline.json)
3. `scripts/overlay.py INICIO DURACAO saida.mp4` (gráficos; rodar em 4 blocos de 101 s em paralelo e concatenar)
4. `scripts/audio.py` (voz + trilha lo-fi com ducking + pops/whooshes)
5. Exportar em 2 passadas e normalizar o áudio com loudnorm em 2 passadas (linear) para -14 LUFS.
