#!/bin/bash
# measure the final file: duration/fps/size, loudness incl. true peak, 20-frame contact sheet
f=${1:-../brag.mp4}
ffprobe -v error -show_entries format=duration,size:stream=codec_type,codec_name,r_frame_rate,nb_frames,width,height,sample_rate -of compact "$f"
ffmpeg -hide_banner -nostats -i "$f" -af ebur128=peak=true -f null - 2>&1 | grep -A 12 "Summary:"
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
ffmpeg -hide_banner -loglevel error -y -i "$f" -vf "fps=20/$d,scale=480:-1,tile=4x5:padding=6:color=magenta" -frames:v 1 stills/contact.jpg
