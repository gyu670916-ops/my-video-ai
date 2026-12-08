#!/usr/bin/env python3
"""把一句一檔的錄音接成一條配音（inputs/voice-self.m4a），並記下每句的起訖秒數。
用法：python3 assemble-voice.py <wav 資料夾（v01.wav…v13.wav，16k 單聲道）>
每句的說話範圍用 faster-whisper 的字詞時間找，前後留一點空間。"""
import sys, json, subprocess, wave, glob
import numpy as np
from faster_whisper import WhisperModel

SRC = sys.argv[1]
PROJ = __import__("pathlib").Path(__file__).resolve().parents[1]
LEAD, GAP, TAIL, PRE, POST = 0.2, 0.06, 1.3, 0.06, 0.12
TEMPO = 1.08  # 整體加快 8%，讓總長接近 35 秒（聽起來仍自然）
SR = 48000

m = WhisperModel("large-v3", device="cpu", compute_type="int8")
pieces, lines, t = [], [], LEAD
files = sorted(glob.glob(f"{SRC}/v*.wav"))
for i, f in enumerate(files):
    w = wave.open(f); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    dur = len(a) / 16000
    segs, _ = m.transcribe(a, language="zh", word_timestamps=True, initial_prompt="以下是繁體中文。")
    ws = [x for s in segs for x in s.words]
    s0, s1 = max(0, ws[0].start - PRE), min(dur, ws[-1].end + POST)
    pieces.append((f, s0, s1))
    lines.append({"i": i + 1, "start": round(t + (ws[0].start - s0) / TEMPO, 3), "end": round(t + (ws[-1].end - s0) / TEMPO, 3)})
    t += (s1 - s0) / TEMPO + GAP
total = t - GAP + TAIL

# 用 ffmpeg 把每段放到對應位置
inputs, filt = [], []
for k, (f, s0, s1) in enumerate(pieces):
    inputs += ["-i", f]
    start = LEAD + sum((p[2] - p[1]) / TEMPO + GAP for p in pieces[:k])
    filt.append(f"[{k}:a]atrim={s0:.3f}:{s1:.3f},asetpts=PTS-STARTPTS,atempo={TEMPO},aresample={SR},"
                f"afade=t=in:d=0.03,afade=t=out:st={(s1-s0)/TEMPO-0.05:.3f}:d=0.05,adelay={int(start*1000)}:all=1[a{k}]")
mix = "".join(f"[a{k}]" for k in range(len(pieces)))
filt.append(f"{mix}amix=inputs={len(pieces)}:normalize=0,apad,atrim=0:{total:.3f},loudnorm=I=-16:TP=-1.5:LRA=11[out]")
out = PROJ / "inputs/voice-self.m4a"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt),
                "-map", "[out]", "-ar", str(SR), "-c:a", "aac", "-b:a", "160k", str(out)], check=True)
json.dump({"total": round(total, 3), "lines": lines}, open(PROJ / "storyboard/voice-lines.json", "w"), indent=1)
print(json.dumps({"total": round(total, 3), "lines": lines}, ensure_ascii=False))
