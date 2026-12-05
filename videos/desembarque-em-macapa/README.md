# Desembarque em Macapá

Vídeo longo 16:9, 3min13, OFICIAL 1080p (2 passadas, 8 Mbps, -14 LUFS), 198 MB.
O mp4 passa do limite do GitHub: fica em `/mnt/project-files/rafa-vlog-caminhao/desembarque-em-macapa/` e é subido manualmente na pasta EDITADO do Drive.

Estrutura: gancho 11s → vinheta de abertura 8,5s → 4 capítulos → vinheta de encerramento 12s (a do Drive) com "Curte e comenta!" animado.
Brutos: "parte 1..10.mp4" da pasta BRUTO (848x480, todos horizontais). Partes 1-4 e 7 são só imagem (vento/motor): áudio baixo, 1,25x, trilha mais presente.

Estilo (igual ao "Segundo dia na balsa"): legendas só com letras, caixas de vidro à esquerda em cima, globo + cidade à direita
(Mazagão, Macapá), capítulos em vidro, logo RA. Novidades: botão "Inscreva-se" animado (cursor clica, vira "Inscrito", sininho balança)
uma vez no capítulo 1; perguntas "Comenta aí" nas caixas; efeitos sonoros (buzina de navio, "ta-da" na rampa, "bi-bi" do caminhão,
tique-taque às 8h22, clique + plim no botão).

## Como refazer
1. `scripts/transcribe.py` (faster-whisper large-v3-turbo; HF_HUB_DISABLE_XET=1)
2. `scripts/build_base.py` (cortes da `scripts/edl.py` → build/base.mkv + timeline.json)
3. `scripts/overlay.py INICIO DURACAO saida.mp4` (4 blocos de 48,2 s em paralelo: g0..g3.mp4)
4. `scripts/audio.py`
5. `scripts/export.sh`
