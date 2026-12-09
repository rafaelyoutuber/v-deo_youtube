# Meu filho vai trabalhar às férias de dezembro dele comigo. Viagem de barco passageiros

Vídeo longo 16:9, 9min33, OFICIAL 1080p (2 passadas, 6,5 Mbps, -14 LUFS).
O mp4 passa do limite do GitHub: fica em `/mnt/project-files/rafa-vlog-caminhao/meu-filho-ferias-viagem-de-barco/` e é subido manualmente na pasta EDITADO do Drive.

Estrutura: gancho 10s (4 falas) → vinheta de abertura 8,5s → 6 capítulos → resumo do dia (foto do Rafa e do Enzo na rede, 9s) → vinheta de encerramento 12s com "Curte e comenta!".
Brutos: "parte 1..40.mp4" da pasta BRUTO (848x480/832x464; partes 11 e 27 verticais, em tela cheia).

## Cortes inteligentes (novidade)
No vídeo anterior alguns cortes interromperam a fala. Agora:
1. `scripts/transcribe.py` gera o tempo de cada palavra (faster-whisper large-v3-turbo, vad_filter).
2. A `scripts/edl.py` marca frases inteiras; `scripts/smartcut.py` ajusta cada ponta: nunca dentro de palavra,
   início 0,16 s antes da 1ª palavra, fim só depois que a energia da voz cai (mín. 0,18 s de folga), sem pegar o começo da próxima fala.
3. `scripts/transcribe_novad.py` faz uma 2ª transcrição sem filtro de voz para conferir as pontas; onde a fala estava colada,
   a EDL fixa `a0` (início) ou `bmax` (fim máximo).
4. `build_base.py` arredonda cada trecho para quadros inteiros e não passa do fim do bruto (áudio e legenda não desalinham).

## Estilo
Igual ao da bike motorizada (legendas só com letras, caixas de vidro à esquerda, globo + cidade à direita, logo RA, zoom de destaque),
com cards ilustrados novos (microfone de lapela, rede, bote salva-vidas, prato), rota animada Macapá → Belém,
4 perguntas "Comenta aí", botão "Inscreva-se" grande uma vez perto da metade (5:19) e buzina de navio REAL (Freesound 365307, CC0) na saída do barco.
Imagem com redução de ruído leve + nitidez + cor (hqdn3d, lanczos, unsharp, eq).

## Como refazer
1. `scripts/transcribe.py`
2. `scripts/build_base.py` (REUSE=1 reaproveita trechos já prontos)
3. `scripts/overlay.py INICIO DURACAO saida.mp4` em blocos paralelos (g0 0-144, g1 144-288, h0..h3 de 72 s a partir de 288)
4. `scripts/audio.py` (precisa de scipy)
5. `scripts/export.sh`
6. Capas: `scripts/upscale.py` (Real-ESRGAN x4plus ONNX) nos quadros p13 22,0 s, p7 6,6 s e p8 4,0 s, depois `scripts/capa.py`.
