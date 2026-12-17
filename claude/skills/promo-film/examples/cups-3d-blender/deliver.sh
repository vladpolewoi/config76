#!/usr/bin/env bash
# deliver.sh FRAMES_DIR PROBE OUT.mp4 [POSTER.jpg]  — composite, encode, mux, measure
set -e
W=/home/user76/code/pastors76/brag-output/work
FR=$1; PR=$2; OUT=$3; POSTER=$4; ARM=${ARM:-46}
V=$W/comp/$(basename "$OUT" .mp4)-video.mp4
if [ -n "$POSTER" ]; then
  python3 $W/comp.py --frames "$FR" --probe "$PR" --video "$V" --poster 620 --poster-out "$POSTER" --arm $ARM
else
  python3 $W/comp.py --frames "$FR" --probe "$PR" --video "$V" --poster 620 --arm $ARM
fi
ffmpeg -v error -y -i "$V" -i $W/audio/score.wav -map 0:v:0 -map 1:a:0 -c:v copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0 -c:a aac -b:a 256k -ar 48000 \
  -movflags +faststart "$OUT"
echo "---- ffprobe"
ffprobe -v error -show_entries stream=codec_name,profile,pix_fmt,width,height,r_frame_rate,nb_frames,color_space,color_transfer,color_primaries,color_range,sample_rate,channels,bit_rate:format=duration,size -of default=nw=1 "$OUT"
echo "---- loudness (encoded AAC)"
ffmpeg -hide_banner -nostats -i "$OUT" -map 0:a -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary/,$p'
