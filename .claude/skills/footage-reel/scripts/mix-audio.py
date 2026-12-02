"""混音：(1) 每段人聲音量統一到 -16 LUFS、同一套 EQ／壓縮，讓現場口播和重錄旁白聽起來一致
(2) 背景音樂墊底，有人聲時自動壓低（ducking）。
用法：python3 .claude/skills/footage-reel/scripts/mix-audio.py projects/<名稱> [--no-music]
輸入 inputs/base.mp4、inputs/bgm.wav；輸出 inputs/base-mix.mp4（--no-music → base-voice.mp4，影像不重新編碼）。
"""
import json, subprocess, sys
NOMUSIC = "--no-music" in sys.argv  # 只統一人聲、不加音樂（給 IG 內建音樂用）
from pathlib import Path

proj = Path([a for a in sys.argv[1:] if not a.startswith("--")][0]).resolve()
inp = proj / "inputs"
tl = json.loads((proj / "timeline.json").read_text(encoding="utf-8"))["segments"]
edl = {s["id"]: s for s in json.loads((proj / "edl.json").read_text(encoding="utf-8"))["segments"]}
TARGET = -16.0

def lufs(a, b):
    out = subprocess.run(["ffmpeg", "-nostats", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(inp / "base.mp4"),
                          "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float([l for l in out.splitlines() if l.strip().startswith("I:")][-1].split()[1])

gains = []
for s in tl:
    e = edl[s["id"]]
    if not (e.get("speech") or e.get("vo")):
        continue
    a, b = s["start"], s["end"]
    if e.get("vo_at"):
        a += e["vo_at"]
    g = max(-6.0, min(6.0, TARGET - lufs(a, b)))
    gains.append((s["start"], s["end"], g))
    print(f"{s['id']:7s} {g:+.1f} dB")

vol = ",".join(f"volume={10 ** (g / 20):.3f}:enable='between(t,{a:.3f},{b:.3f})'" for a, b, g in gains)
voice = (f"[0:a]{vol},highpass=f=100,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1:g=2,"
         f"acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=1.5,asplit=2[v][sc]")
music = f"[1:a]volume={0 if NOMUSIC else 0.32},aresample=48000[m]"
duck = "[m][sc]sidechaincompress=threshold=0.03:ratio=8:attack=40:release=450:makeup=1[md]"
mix = "[v][md]amix=inputs=2:normalize=0,alimiter=limit=0.89[a]"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(inp / "base.mp4"), "-i", str(inp / "bgm.wav"),
                "-filter_complex", ";".join([voice, music, duck, mix]),
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                str(inp / ("base-voice.mp4" if NOMUSIC else "base-mix.mp4"))], check=True)
print("完成：inputs/" + ("base-voice.mp4" if NOMUSIC else "base-mix.mp4"))
