# Short: Carreta tombada, 2 horas na fila e meu filho virou meu ajudante na descarga

- Melhores momentos do vídeo do canal de 12/12/2026 (`videos/carreta-tombada-e-meu-filho-de-ajudante/`), refeitos dos brutos
  (partes 1, 2, 3, 4, 26, 30, 32 e 35 da pasta BRUTO), 12 trechos com frases inteiras (smartcut, sem cortar fala).
- 9:16 (1080x1920, 30 fps), 1:31, -14 LUFS, ~95 MB.
- Modelo do Short anterior: vídeo em cima, faixa fixa "ASSISTA O VÍDEO COMPLETO NO CANAL" logo acima da faixa do título no meio
  (âmbar e pulsando no último trecho), selfie do Rafa com o Enzo ("parte 18.jpeg") embaixo com texto grande em 4 fases:
  CARRETA TOMBADA! → 2 HORAS NA FILA! → ENZO AJUDANTE! → VÍDEO COMPLETO NO CANAL!
- Trilha (v2, pedido da Eduarda: outra música e bem mais baixa): violão acústico solo tocado por pessoa, CC0, 44,1 kHz estéreo,
  do dataset mrfakename/cc0-music-captioned (arquivo 1616.wav; achado com `scan_cc0.py` e baixado com `get_cc0.py`).
  Ducking: -23 dB sob a fala, -18 dB nas pausas (uns 7 dB abaixo da v1). A v1 usava ukulele do Freesound em 16 kHz.
- Ordem: `build.py` → `fx_times.py` → `overlay.py` em 4 blocos de 685 quadros (g0..g3) → `audio.py` → `export.sh`.
- O mp4 final vai por Git LFS neste branch (baixar pela página do arquivo no GitHub, "Download raw file") e na pasta do projeto
  `rafa-vlog-caminhao/shorts/carreta-tombada-e-meu-filho-de-ajudante/`.
