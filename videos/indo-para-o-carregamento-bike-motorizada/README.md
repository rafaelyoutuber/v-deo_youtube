# Indo para o carregamento e voltando na bike motorizada

Vídeo longo 16:9, 9min43, OFICIAL 1080p (2 passadas, 6,5 Mbps, -14,6 LUFS, 489 MB).
O mp4 passa do limite do GitHub: fica em `/mnt/project-files/rafa-vlog-caminhao/bike-motorizada/` e é subido manualmente na pasta EDITADO do Drive.
No Drive (EDITADO) ficam a capa 1, a capa 2, o doc de título/descrição e uma prévia leve em partes (~7 MB cada).

Estrutura: gancho 12s (3 takes) → vinheta de abertura 8,5s → 7 capítulos → resumo do dia (foto da bike, 9s) → vinheta de encerramento 12s com "Curte e comenta!".
Brutos: "parte 1..39.mp4" da pasta BRUTO (832x464; partes 9 e 15 não estavam na pasta; parte 31 vertical de 2,6s ficou de fora). Foto "capa.jpeg" (a 40) no resumo e na capa.

Estilo igual ao "Primeira entrega em Macapá" (legendas só com letras, caixas de vidro à esquerda, globo + cidade à direita, logo RA, zoom de destaque),
com novidades: trechos em que ele ajeita o tripé na cabeça ou o celular acelerados (3-4x, com selo), card animado da rota Mazagão → Macapá (km contando),
cards ilustrados (madeira, bike motorizada, galão de gasolina), resumo do dia com os números, 5 perguntas "Comenta aí",
botão "Inscreva-se" grande uma vez, perto da metade (4:41), e sons REAIS do Freesound (CC0): galo no "Bom dia" (452352, Kinoton),
buzina de caminhão (576351, lcscrts) e caixa registradora no "Rodou bem" (311012, modularsamples).
Cidades: Macapá, Oiapoque, Mazagão.

## Como refazer
1. `scripts/transcribe.py` (faster-whisper large-v3-turbo, vad_filter; HF_HUB_DISABLE_XET=1)
2. `scripts/build_base.py` (cortes da `scripts/edl.py` → build/base.mkv + timeline.json)
3. `scripts/overlay.py INICIO DURACAO saida.mp4` (4 blocos de 4377 quadros = 145,9 s em paralelo: g0..g3.mp4; o último com 160 s)
4. `scripts/audio.py` (precisa de scipy)
5. `scripts/export.sh`
6. Capas: quadros mais nítidos (p38 6,0 s e p28 20,7 s, perto de quadro-chave) ampliados 4x com `scripts/upscale.py` (Real-ESRGAN x4plus ONNX do Hugging Face, bukuroo/RealESRGAN-ONNX), depois `scripts/capa.py` (1280x720). Os quadros da estrada de chão (p29) são comprimidos demais para capa.
