# Short: parados na militar estadual do Pará

- Brutos: "parte 1", "parte 2" e "parte 3" da pasta BRUTO (enviados 10/12/2026).
- Formato 9:16 (1080x1920, 30 fps), 1:06, -14 LUFS.
- Modelo da referência enviada pela Eduarda: vídeo em cima, faixa com o título no meio, imagem com texto grande embaixo
  ("PARADOS!!" em âmbar, trocando para "LIBERADOS!" em verde quando o policial libera).
- Estilo do canal: legenda só com letras (branco + palavra ativa âmbar suave), caixas de vidro à esquerda, card do Pará com globo,
  trilha lo-fi com ducking. Cortes ajustados por `smartcut.py` (nunca no meio da fala).
- Ordem: `transcribe.py` → `build.py` (painel de vídeo) → `overlay.py` em 4 blocos de 16,5 s → `audio.py` → `export.sh`.
- O mp4 final (45 MB) fica na pasta do projeto `rafa-vlog-caminhao/shorts/parados-na-militar-estadual-do-para/`.
