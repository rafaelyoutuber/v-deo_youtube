#!/bin/bash
# Junta os blocos, exporta o Short OFICIAL 1080x1920 (-14 LUFS) e a prévia leve para celular.
set -e
cd /home/user/short/build
OUT=parados-na-militar-estadual-do-para-SHORT-OFICIAL-1080x1920.mp4
printf "file 'g0.mp4'\nfile 'g1.mp4'\nfile 'g2.mp4'\nfile 'g3.mp4'\n" > g.txt
ffmpeg -v error -y -f concat -safe 0 -i g.txt -c copy gfx.mp4
J=$(ffmpeg -i audio.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
MI=$(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(f\"measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}\")")
ffmpeg -v error -y -i gfx.mp4 -i audio.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 17 -maxrate 14M -bufsize 20M -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -af "loudnorm=I=-14:TP=-1.5:LRA=11:$MI:linear=true" -movflags +faststart -shortest $OUT
# prévia ~6,5 MB (720x1280, 2 passadas)
ffmpeg -v error -y -i $OUT -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -b:v 700k -pass 1 -passlogfile prev -an -f mp4 /dev/null
ffmpeg -v error -y -i $OUT -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -b:v 700k -pass 2 -passlogfile prev -c:a aac -b:a 64k -movflags +faststart previa-720p-leve.mp4
ls -la $OUT previa-720p-leve.mp4
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of compact $OUT
ffmpeg -i $OUT -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1
