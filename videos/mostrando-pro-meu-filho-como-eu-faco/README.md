# mostrando pro meu filho como eu faço

Vídeo longo 16:9, 10min46, OFICIAL 1080p (2 passadas, 5,8 Mbps para caber no limite de ~500 MB da pasta do projeto, -14 LUFS).
O mp4 passa do limite do GitHub: fica em `/mnt/project-files/rafa-vlog-caminhao/mostrando-pro-meu-filho-como-eu-faco/` e é subido manualmente na pasta EDITADO do Drive.

Estrutura: gancho 15s (4 falas) → vinheta de abertura 8,5s → 9 capítulos → resumo do dia (9s) → vinheta de encerramento 12s com "Curte e comenta!".
Brutos: "parte 1..49.mp4" da pasta BRUTO (832x464; parte 44 vertical em tela cheia; a parte 23 não veio) + "foto na balanca.jpeg".

## Novidades desta edição
- Brutos de madrugada clareados (gamma por parte + redução de ruído mais forte), ver `NIGHT` em `scripts/edl.py`.
- Card "Checklist da manhã" que vai marcando cada etapa (ligar e esperar a leitura, balão de ar, pneus, estepes e lanternas).
- Foto do caminhão na balança com flash e som real de câmera; peso líquido animado (contador até 28.590 kg + bipe).
- Card "Quem foi Bernardo Sayão" sobre a estrada (o Rafa prometeu pesquisar no vídeo).
- Rota animada Pará → Maranhão → Tocantins → Goiás; globos de Paragominas e do Maranhão; ilustrações de marreta, moedas, café e nota.
- Sons reais CC0 (Freesound via LAION): galo, caixa registradora, câmera, bipe, ar comprimido no suspensor, buzina a ar (pasta `sfx/`).

## Como refazer
1. `scripts/transcribe.py` e `scripts/transcribe_novad.py` (conferência das pontas)
2. `scripts/build_base.py` (REUSE=1 reaproveita trechos; 3 trechos em paralelo)
3. `scripts/overlay.py INICIO DURACAO saida.mp4` em 4 blocos de 161,57 s (g0..g3)
4. `scripts/audio.py` (precisa de scipy)
5. `scripts/export.sh`
6. Capas: `scripts/upscale.py` (Real-ESRGAN x4plus ONNX) nos quadros p9 7,5 s, p35 22,0 s e p21 6,0 s, depois `scripts/capa.py`.
