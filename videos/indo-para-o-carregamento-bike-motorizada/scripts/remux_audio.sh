#!/bin/bash
# Troca só o áudio do OFICIAL (vídeo copiado, sem re-encodar) e normaliza a -14 LUFS.
set -e
cd /home/user/bike/build
IN=indo-para-o-carregamento-bike-motorizada-OFICIAL-1080p.mp4; OUT=oficial-novo-audio.mp4
J=$(ffmpeg -i audio.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
MI=$(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(f\"measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}\")")
ffmpeg -v error -y -i $IN -i audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -af "loudnorm=I=-14:TP=-1.5:LRA=11:$MI:linear=true" -movflags +faststart -shortest $OUT
mv $OUT $IN
ffmpeg -i $IN -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1
