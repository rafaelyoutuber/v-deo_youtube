# Short: encontrei um amigo de longa data

- Brutos: "parte 1" a "parte 4" da pasta BRUTO (enviados 10/12/2026; parte 4 vertical). Reencontro à noite no posto com o amigo
  (filho do Ceará do Breu, que entregou a primeira carreta ao Rafa), carreta dele saindo e a estrada rumo a Paragominas.
- Formato 9:16 (1080x1920, 30 fps), 0:57, -14 LUFS.
- Mesmo modelo do Short anterior: vídeo em cima, faixa com o título no meio, imagem com texto grande embaixo
  ("REENCONTRO!" em âmbar, trocando para "BOA VIAGEM!" em verde quando a carreta do amigo sai). Texto grande embaixo da imagem, sem cobrir os rostos.
- Trilha NOVA (pedido da Eduarda: diferente da lo-fi): violão dedilhado G-D-Em-C a 78 bpm, com ducking na fala.
- Cortes ajustados por `smartcut.py` (nunca no meio da fala); recorte que cobre o painel serve para brutos deitados e em pé (parte 4).
- Ordem: `transcribe.py` → `build.py` → `overlay.py` em 4 blocos de 14,4 s → `fx_times.py` → `audio.py` → `export.sh`. Sem prévia leve.
- O mp4 final (47 MB) fica na pasta do projeto `rafa-vlog-caminhao/shorts/encontrei-um-amigo-de-longa-data/`.
