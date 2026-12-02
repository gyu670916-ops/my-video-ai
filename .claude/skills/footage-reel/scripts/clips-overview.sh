#!/usr/bin/env bash
# 素材總覽：列出每支原始影片的長度／解析度／音量，並做兩張縮圖總表（每支取 1/4、3/4 處各一格）。
# 用法：bash .claude/skills/footage-reel/scripts/clips-overview.sh <原始影片資料夾> <輸出資料夾>
set -euo pipefail
SRC="$1"; OUT="$2"; mkdir -p "$OUT/frames" "$OUT/wav"
cd "$SRC"
for f in *.mov *.MOV *.mp4; do
  [ -e "$f" ] || continue
  n=$(echo "$f" | sed -E 's/.*IMG_([0-9]+)\..*/\1/')
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  wh=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$f")
  vol=$(ffmpeg -nostats -i "$f" -af volumedetect -vn -f null - 2>&1 | grep -oE 'mean_volume: [-0-9.]+' | cut -d' ' -f2)
  printf "IMG_%s\t%5.1f 秒\t%s\t平均音量 %s dB\n" "$n" "$d" "$wh" "$vol"
  for k in 1 2; do
    t=$(python3 -c "print($d*($k*2-1)/4)")
    ffmpeg -y -loglevel error -ss "$t" -i "$f" -frames:v 1 \
      -vf "scale=240:-2,drawtext=text='$n-$k':fontcolor=yellow:fontsize=22:x=6:y=6:box=1:boxcolor=black" "$OUT/frames/$n-$k.png"
  done
  ffmpeg -y -loglevel error -i "$f" -vn -ac 1 -ar 16000 "$OUT/wav/$n.wav"
done
cd "$OUT/frames"
for k in 1 2; do
  ffmpeg -y -loglevel error -pattern_type glob -i "*-$k.png" \
    -vf "scale=240:426:force_original_aspect_ratio=decrease,pad=240:426:-1:-1,tile=8x3:padding=4" -frames:v 1 "../sheet$k.jpg"
done
echo "縮圖總表：$OUT/sheet1.jpg、$OUT/sheet2.jpg；音檔：$OUT/wav/"
