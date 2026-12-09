#!/bin/bash
# Junta os blocos de gráficos, exporta OFICIAL 1080p em 2 passadas e normaliza o áudio a -14 LUFS (2 passadas, linear).
set -e
cd /home/user/ferias/build
OUT=meu-filho-ferias-viagem-de-barco-OFICIAL-1080p.mp4
printf "file 'g0.mp4'\nfile 'g1.mp4'\nfile 'h0.mp4'\nfile 'h1.mp4'\nfile 'h2.mp4'\nfile 'h3.mp4'\n" > g.txt
ffmpeg -v error -y -f concat -safe 0 -i g.txt -c copy gfx.mp4
ffmpeg -v error -y -i gfx.mp4 -c:v libx264 -preset slow -b:v 6500k -pass 1 -passlogfile ofi -an -f mp4 /dev/null
J=$(ffmpeg -i audio.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
MI=$(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(f\"measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}\")")
ffmpeg -v error -y -i gfx.mp4 -i audio.wav -map 0:v -map 1:a -c:v libx264 -preset slow -b:v 6500k -pass 2 -passlogfile ofi -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -af "loudnorm=I=-14:TP=-1.5:LRA=11:$MI:linear=true" -movflags +faststart -shortest $OUT
ls -la $OUT
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of compact $OUT
ffmpeg -i $OUT -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1
