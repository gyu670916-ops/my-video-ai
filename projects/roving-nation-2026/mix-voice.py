#!/usr/bin/env python3
"""把口播錄音（inputs/voice/vo_01～12.m4a）放進影片，現場聲在講話時自動壓低，並加上同步字幕。
用法：先跑 build.sh，再跑 python3 projects/roving-nation-2026/mix-voice.py
"""
import subprocess
from pathlib import Path

P = Path(__file__).resolve().parent
VIDEO = P / "output/roving-nation-2026.mp4"
OUT = P / "output/roving-nation-2026-voice.mp4"

# 每段錄音：檔案、講話的起訖秒數（去掉前後空白）、要對齊的畫面起點（秒）、字幕
CLIPS = [
    ("vo_01.m4a", 0.65, 3.60, 0.0, "今年又帶荳荳來漂遊者森林音樂祭了"),
    ("vo_02.m4a", 0.65, 2.27, 4.0, "週六天氣比較好"),
    ("vo_03.m4a", 0.50, 4.20, 6.0, "每年會場都超級好拍，殺光所有底片"),
    ("vo_04.m4a", 0.33, 2.95, 10.1, "還有很多小朋友可以玩的遊樂設施"),
    ("vo_05.m4a", 0.60, 2.37, 12.4, "攀岩、投籃、飛鏢"),
    ("vo_06.m4a", 0.76, 2.75, 14.4, "推車也可以玩一整個下午"),
    ("vo_07.m4a", 0.38, 2.17, 16.7, "還有拍貼機可以上去拍"),
    ("vo_08.m4a", 0.72, 2.99, 18.8, "耳罩戴好，從小就知道要趴竿"),
    ("vo_09.m4a", 0.68, 2.70, 21.4, "從白天聽到夜晚"),
    ("vo_10.m4a", 0.60, 1.84, 23.9, "還捨不得走呢"),
    ("vo_11.m4a", 0.63, 2.65, 26.4, "荳荳說：我明年還要來！"),
    ("vo_12.m4a", 0.84, 4.42, None, "荳荳：我明年要去漂遊者！"),
]
LEAD, GAP = 0.15, 0.25

inputs, parts, t_prev = ["-i", str(VIDEO)], [], 0.0
subs = []
for i, (f, a, b, at, text) in enumerate(CLIPS, start=1):
    start = max((at if at is not None else 0) + LEAD, t_prev + GAP)
    t_prev = start + (b - a)
    print(f"{f}: {start:5.2f} → {t_prev:5.2f}  {text}")
    subs.append((start, t_prev + 0.15, text))
    inputs += ["-i", str(P / "inputs/voice" / f)]
    ms = int(start * 1000)
    parts.append(f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,"
                 f"afade=t=out:st={b-a-0.06:.2f}:d=0.06,aformat=sample_rates=48000:channel_layouts=stereo,"
                 f"adelay={ms}|{ms}[v{i}]")
n = len(CLIPS)
fc = ";".join(parts)
fc += ";" + "".join(f"[v{i}]" for i in range(1, n + 1)) + f"amix=inputs={n}:normalize=0,loudnorm=I=-16:TP=-1.5,asplit=2[vo][sc]"
FONT = P.parents[1] / "fonts/jf-openhuninn-2.1.ttf"
sub = ",".join(
    f"drawtext=fontfile={FONT}:text='{t}':fontsize=60:fontcolor=0xF4EBDD:borderw=7:bordercolor=0x7B2D35:"
    f"shadowcolor=black@0.4:shadowx=3:shadowy=4:x=(w-text_w)/2:y=h*0.74:enable='between(t,{a:.2f},{b:.2f})'"
    for a, b, t in subs)
fc += f";[0:v]{sub}[v]"
fc += ";[0:a]volume=1.4[amb];[amb][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck]"
fc += ";[duck][vo]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(OUT)], check=True)
print("完成：", OUT)
