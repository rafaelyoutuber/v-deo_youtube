# Primeira entrega em Macapá

Vídeo longo 16:9, 7min30, OFICIAL 1080p (2 passadas, 8 Mbps, -14 LUFS), 462 MB.
O mp4 passa do limite do GitHub: fica em `/mnt/project-files/rafa-vlog-caminhao/primeira-entrega-em-macapa/` e é subido manualmente na pasta EDITADO do Drive.
No Drive (EDITADO) ficam a capa 1, a capa 2, o doc de título/descrição e uma prévia leve em 2 partes (480p, ~7 MB cada).

Estrutura: gancho 10s (4 takes) → vinheta de abertura 8,5s → 5 capítulos → vinheta de encerramento 12s com "Curte e comenta!".
Brutos: "parte 1..28.mp4" da pasta BRUTO (832x464; parte 22 é vertical e entra em tela cheia).

Estilo igual ao "Desembarque em Macapá" (legendas só com letras, caixas de vidro à esquerda, globo + cidade à direita, capítulos, logo RA),
com melhorias: zoom de destaque nas falas engraçadas ("Vai começar o show", "Cachorro Louco"), selo "▶▶ 5x" nos trechos acelerados
(descarga em timelapse), cards ilustrados à direita (cafezinho, canhotos, almoço), 4 perguntas "Comenta aí", botão "Inscreva-se"
maior, animado uma vez perto da metade (3:46), latido de cachorro REAL (Freesound 585495, apovedq, CC0) no "Cachorro Louco", efeitos sonoros (tique-taque, bi-bi, ta-da, boing, ka-ching, brilho, fita acelerando).
Cidades: Macapá, Mazagão, Santana, Oiapoque.

## Como refazer
1. `scripts/transcribe.py` (faster-whisper large-v3-turbo, vad_filter; HF_HUB_DISABLE_XET=1)
2. `scripts/build_base.py` (cortes da `scripts/edl.py` → build/base.mkv + timeline.json)
3. `scripts/overlay.py INICIO DURACAO saida.mp4` (4 blocos de 112,4 s = 3372 quadros, em paralelo: g0..g3.mp4; o último com 120 s)
4. `scripts/audio.py` (precisa de scipy)
5. `scripts/export.sh`
6. `scripts/capa.py` (capas 1280x720)
