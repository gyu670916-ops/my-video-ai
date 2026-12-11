#!/usr/bin/env python3
"""把使用者的 5 段口播剪掉開頭雜音／空白，輕度降噪、音量拉齊，放到腳本各段的時間點，輸出 30 秒 inputs/voice.m4a。
用法：python3 storyboard/build-voice.py（在專案資料夾執行）"""
import os, subprocess, sys
# 加 --happy：音調略升、稍微加快、聲音調亮，聽起來比較開心（輸出 inputs/voice-happy.m4a）
HAPPY = "--happy" in sys.argv
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
# (檔案, 說話開始, 說話結束, 放在影片第幾秒, 加速倍數)
TAKES = [
    ("inputs/voice/take-14.m4a", 0.72, 4.12, 0.05, 1.07),   # 0–3   荳荳，聽說新光三越裡藏著一個耶誕禮物！
    ("inputs/voice/take-15.m4a", 0.58, 4.82, 3.20, 1.09),   # 3–7   今年耶誕，走進新光三越，有寶可夢還有……
    ("inputs/voice/take-16.m4a", 0.64, 6.40, 7.15, 1.00),   # 7–13  只要有新光三越兒童卡＋不限金額消費…
    ("inputs/voice/take-17.m4a", 0.56, 5.02, 13.30, 1.00),  # 13–21 故事裡的小恐龍…
    ("inputs/voice/take-18.m4a", 0.72, 5.12, 21.20, 1.00),  # 21–30 想知道怎麼領？追蹤我，留言「繪本」…
]
K = 1.04 if HAPPY else 1.0
OUT = "inputs/voice-happy.m4a" if HAPPY else "inputs/voice.m4a"
args, parts = [], []
for i, (f, s, e, at, sp) in enumerate(TAKES):
    args += ["-i", f]
    d = e - s
    chain = (f"[{i}:a]atrim={s}:{e},asetpts=PTS-STARTPTS,highpass=f=80,afftdn=nf=-25,"
             + (f"rubberband=pitch=1.07:tempo={sp * 1.04:.3f}:formant=preserved:pitchq=quality,"
                "equalizer=f=2800:t=q:w=1:g=3,highshelf=f=5000:g=3,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,"
                if HAPPY else (f"atempo={sp}," if sp != 1 else ""))
             + f"afade=t=in:d=0.03,afade=t=out:st={d/(sp*K)-0.08:.3f}:d=0.08,aresample=48000,"
             f"adelay={int(at*1000)}|{int(at*1000)}[a{i}]")
    parts.append(chain)
mix = "".join(f"[a{i}]" for i in range(len(TAKES)))
fc = ";".join(parts) + f";{mix}amix=inputs={len(TAKES)}:normalize=0,apad,atrim=0:30,loudnorm=I=-15:TP=-1.5:LRA=9[out]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-map", "[out]", "-ac", "2", "-ar", "48000",
                "-c:a", "aac", "-b:a", "192k", OUT], check=True)
for f, s, e, at, sp in TAKES:
    print(f"{os.path.basename(f)}：{at:.2f}–{at + (e - s) / (sp * K):.2f} 秒")
