#!/usr/bin/env bash
# 把實拍素材剪成 30 秒、1080×1920、30fps 的背景影片 inputs/bg.mp4（無聲）
# HDR（HLG）素材先轉 SDR，避免顏色發白。用法：bash storyboard/build-bg.sh（在專案資料夾執行）
set -euo pipefail
cd "$(dirname "$0")/.."
F=inputs/footage; T=$(mktemp -d)
FIT="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"
SDR="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
n=0
seg() { # 檔案 起 長度 [放慢倍數]
  local f=$1 ss=$2 d=$3 slow=${4:-1} pre=""
  if ffprobe -v error -select_streams v -show_entries stream=color_transfer -of csv=p=0 "$f" | grep -q b67; then pre="$SDR,"; fi
  n=$((n+1))
  ffmpeg -v error -y -ss "$ss" -i "$f" -an -vf "${pre}setpts=$slow*PTS,fps=30,$FIT,format=yuv420p" -t "$d" \
    -c:v libx264 -preset veryfast -crf 16 -color_primaries bt709 -color_trc bt709 -colorspace bt709 "$T/$(printf %02d $n).mp4"
}
img() { # 圖檔 長度 起始放大 結束放大 [推近的垂直位置 0上~1下]
  local f=$1 d=$2 z0=$3 z1=$4 fy=${5:-0.5} fr; fr=$(python3 -c "print(round($d*30))")
  n=$((n+1))
  ffmpeg -v error -y -loop 1 -i "$f" -vf "scale=2160:3840,zoompan=z='$z0+($z1-$z0)*on/$fr':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*$fy':d=$fr:s=1080x1920:fps=30,setsar=1,format=yuv420p" \
    -frames:v "$fr" -c:v libx264 -preset veryfast -crf 16 "$T/$(printf %02d $n).mp4"
}
seg $F/ce64af16-*.mov 0.2 1.5          # S1 門口
seg $F/0c5e8e61-*.mov 0.3 1.5          # S2 荳荳＋傑尼龜
seg $F/8f924b95-*.mov 0.2 0.8          # S3 快剪
seg $F/2fefdfe0-*.mov 0.5 0.8
seg $F/97fe3f3b-*.mov 0.8 0.8
seg $F/0124f023-*.mov 0.8 0.8
seg $F/bf937505-*.mov 2.0 0.8
img inputs/kids-card.png 1.2 1.0 1.0   # S4 兒童卡（動畫在 HTML 做）
img inputs/book-cover.jpg 4.8 1.0 1.25 0.85 # S5 繪本封面慢推
seg $F/fc952852-*.mov 0 5.0 1.5        # S6 翻繪本（放慢 1.5 倍）
seg $F/e12c451a-*.mov 0 1.5            # S7 星星
seg $F/371449b6-*.mov 0.5 1.5
seg $F/f4f375cc-*.mov 0 9.0            # S8 CTA
ls "$T"/*.mp4 | sed "s/^/file '/;s/$/'/" > "$T/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$T/list.txt" -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -r 30 inputs/bg.mp4
rm -rf "$T"
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of csv=p=0 inputs/bg.mp4
