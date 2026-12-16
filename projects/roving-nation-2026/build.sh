#!/usr/bin/env bash
# 漂遊者森林音樂祭 2026：30 秒遊記 Reels（照片＋實拍，保留一點現場聲）
# 用法：bash projects/roving-nation-2026/build.sh
set -euo pipefail
cd "$(dirname "$0")"
IN=inputs; TMP=output/segments; OUT=output/roving-nation-2026.mp4
FONT=../../fonts/jf-openhuninn-2.1.ttf   # jf open 粉圓（SIL OFL 1.1 開源字型）
VOL=0.35        # 現場聲音量（1＝原音）
mkdir -p "$TMP"; rm -f "$TMP"/*.mp4 "$TMP/list.txt"

FIT="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"
txt() { # 大字（配色取自音樂祭主視覺：米白字＋酒紅框，標題古銅金）：$1 文字，$2 y 位置，$3 字級，$4 字色，$5 邊框色
  local t="${1}" y="${2:-h*0.16}" s="${3:-100}" c="${4:-0xF4EBDD}" b="${5:-0x7B2D35}"
  echo "drawtext=fontfile=$FONT:text='$t':fontsize=$s:fontcolor=$c:borderw=12:bordercolor=$b:shadowcolor=black@0.45:shadowx=6:shadowy=8:x=(w-text_w)/2:y=$y"
}
n=0
seg_photo() { # 檔名 秒數 文字濾鏡
  n=$((n+1)); local fr; fr=$(python3 -c "print(int($2*30))")
  ffmpeg -v error -y -loop 1 -i "$IN/$1" -f lavfi -i anullsrc=r=48000:cl=stereo -t "$2" \
    -filter_complex "[0]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='1+0.08*on/$fr':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=$fr:s=1080x1920:fps=30,setsar=1${3:+,$3},format=yuv420p[v]" \
    -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 19 -r 30 -c:a aac -b:a 160k -ar 48000 -t "$2" "$TMP/$(printf %02d $n).mp4"
  echo "file '$(printf %02d $n).mp4'" >> "$TMP/list.txt"
}
seg_video() { # 檔名 起點 秒數 文字濾鏡
  n=$((n+1)); local fo; fo=$(python3 -c "print($3-${FADE:-0.2})")
  ffmpeg -v error -y -ss "$2" -t "$3" -i "$IN/$1" \
    -vf "$FIT,tpad=stop_mode=clone:stop_duration=1,fps=30${4:+,$4},format=yuv420p" \
    -af "volume=$VOL,afade=t=in:d=0.2,afade=t=out:st=$fo:d=${FADE:-0.2},aresample=48000,aformat=channel_layouts=stereo" \
    -c:v libx264 -preset medium -crf 19 -r 30 -c:a aac -b:a 160k -ar 48000 -t "$3" "$TMP/$(printf %02d $n).mp4"
  echo "file '$(printf %02d $n).mp4'" >> "$TMP/list.txt"
}

# Logo 看板動圖會往下飄：先做穩定（固定畫面）＋自動放大裁掉黑邊
if [ ! -f "$IN/LIVE_9321_stab.mp4" ]; then
  ffmpeg -v error -y -i "$IN/LIVE_9321.mov" -vf vidstabdetect=tripod=1:result=$TMP/9321.trf -f null -
  ffmpeg -v error -y -i "$IN/LIVE_9321.mov" -vf "vidstabtransform=tripod=1:input=$TMP/9321.trf:optzoom=1:interpol=bicubic" \
    -t 1.6 -c:v libx264 -crf 16 -c:a copy "$IN/LIVE_9321_stab.mp4"
fi

seg_video LIVE_9316.mov 0.3 2.5 "$(txt '漂遊者森林音樂祭' 'h*0.09' 104 0xE2C08E 0x7B2D35),$(txt '2026' 'h*0.09+135' 120 0xF4EBDD 0x1C1A1C)"
seg_video LIVE_wristband.mov 0.5 1.5 "$(txt '裝備就緒  出發！')"
seg_video LIVE_9321_stab.mp4 0.35 2.0 ""
seg_video IMG_9357.mov 1.0 2.0 "$(txt '整片草地都是遊樂場')"
seg_video LIVE_9326.mov 0.55 2.1 "$(txt '哈囉～' 'h*0.10')"
seg_video LIVE_9319.mov 0.0 2.3 "$(txt '攀岩  投籃' 'h*0.10')"
seg_video LIVE_darts.mov 0.4 2.0 "$(txt '射飛鏢！' 'h*0.10')"
seg_video LIVE_9353.mov 0.4 2.3 "$(txt '推車也能玩一下午' 'h*0.10')"
seg_video LIVE_9335.mov 0.0 2.1 "$(txt '還有拍貼車' 'h*0.10')"
seg_video IMG_9361.mov 3.5 2.6 "$(txt '耳罩戴好' 'h*0.10')"
seg_video video_644619943157432595-1B0tHupQ.mp4 4.0 2.5 "$(txt '小小樂迷上線' 'h*0.16')"
seg_video 20261212_213853.mp4 0.0 2.5 "$(txt '天黑之後' 'h*0.16')"
FADE=1.2 seg_video 20261212_213853.mp4 8.0 8.5 "$(txt '荳荳：明年還要來！' 'h*0.16' 100 0xE2C08E 0x7B2D35)"

ffmpeg -v error -y -f concat -safe 0 -i "$TMP/list.txt" -c copy -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
echo "完成：$OUT"
