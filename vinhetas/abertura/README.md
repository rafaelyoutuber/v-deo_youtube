# Vinheta de abertura (versão longa, 8,5 s)

1920x1080, 30 fps. Versão estendida da vinheta oficial de 6 s, mesmo estilo grafite/âmbar.

Mudanças em relação à de 6 s:
- 6 batidas em vez de 4: ESTRADA, CARGA, DIESEL, CAMINHÃO, ROTINA, VIDA REAL (contador 01/06 a 06/06).
- Logo RA + RAFAEL ALENCAR + VIDA NA ESTRADA fica 1,5 s a mais na tela, com um segundo brilho passando na logo.
- Áudio sintetizado (audio.py) acompanha a nova linha do tempo.
- Imagens das batidas recortadas no topo para não mostrar a legenda e a logo já gravadas no vlog.

## Como gerar
1. Extrair 26 frames de cada trecho do vlog 1 ("VÍDEO 1 - ABASTECIMENTO.mp4"), segundos 508, 300, 418, 958, 540, 268, 20, 289:
   `ffmpeg -ss <seg> -i vlog1.mp4 -frames:v 26 -r 30 -q:v 2 /home/user/vin/clips/<seg>/%03d.jpg`
2. `python3 audio.py` → vinheta.wav
3. `python3 render.py video video.mp4`
4. `ffmpeg -i video.mp4 -i vinheta.wav -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart vinheta-abertura-dinamica-1080p-8s5.mp4`

Fonte: Big Shoulders Bold (OFL). Ajuste DUR/NH/HOLD no topo do render.py para mudar a duração.
