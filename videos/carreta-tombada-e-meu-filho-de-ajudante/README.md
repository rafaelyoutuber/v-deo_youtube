# Carreta tombada, 2 horas na fila e meu filho virou meu ajudante na descarga

Vídeo longo 16:9, 13min54, OFICIAL 1080p (2 passadas, 4,4 Mbps para caber no limite de ~500 MB da pasta do projeto, -14 LUFS).
O mp4 passa do limite do GitHub: fica em `/mnt/project-files/rafa-vlog-caminhao/carreta-tombada-e-meu-filho-de-ajudante/` e é subido manualmente na pasta EDITADO do Drive.

Estrutura: gancho 20s (4 falas) → vinheta de abertura 8,5s → 8 capítulos → despedida do Rafa com o Enzo → resumo da viagem (9s) → vinheta de encerramento 12s com "Curte e comenta!".
Brutos: "parte 1..35.mp4" da pasta BRUTO (832x464; 31, 33 e 34 verticais em tela cheia) + "parte 18.jpeg" (selfie do Rafa com o Enzo, usada como foto do dia com flash).

## Novidades desta edição
- Relógio animado da fila (16h10 → 18h00, "quase 2 horas!").
- Régua animada com o tamanho da carreta (13,5 m) na manobra; card com os tamanhos da madeira (4,5 / 5 / 5,5 m).
- "Conquista do Enzo desbloqueada": selo com troféu quando o Enzo aprende/ajuda (checklist, lona, cintas).
- Rotas animadas Guaraí → Divisa → Goiânia e Amapá → Goiás; globos de Guaraí, Talismã e Goiânia; ilustração do dormente.
- Sons reais CC0 novos (Freesound via LAION): buzina de trem 135377, sirene 611419, catraca 32133, porta 495558, chuva 485629 (pasta `sfx/`), além dos já usados.
- Montagem mais rápida: cada trecho busca direto no ponto do bruto (`-ss` antes do `-i`).

## Como refazer
1. `scripts/transcribe.py` e `scripts/transcribe_novad.py` (conferência das pontas)
2. `scripts/build_base.py` (REUSE=1 reaproveita trechos; 3 trechos em paralelo)
3. `scripts/overlay.py INICIO DURACAO saida.mp4` em 4 blocos de 208,5 s (g0..g3)
4. `scripts/audio.py` (precisa de scipy)
5. `scripts/export.sh`
6. Capas: `scripts/upscale.py` (Real-ESRGAN x4plus ONNX) nos quadros p5 1,2 s, p3 22 s e p34 0,3 s, depois `scripts/capa.py`.
