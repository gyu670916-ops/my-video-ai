"""限動版（約 15 秒）：價格開頭（含口播）→ 7 個亮點快剪（只有音樂）→ CTA（含口播）。
從 build-base.py 產生的 inputs/segs/ 片段剪出 inputs/story-base.mp4，再混背景音樂 → inputs/story-mix.mp4。
片段時間寫在 story.json 的 timeline（給字卡用）。
"""
import json, subprocess
from pathlib import Path

proj = Path(__file__).resolve().parent
segs = proj / "inputs" / "segs"
work = proj / "inputs" / "story"; work.mkdir(parents=True, exist_ok=True)
# (片段檔, 從第幾秒, 長度, 保留人聲?, 字卡中文, 字卡英文)
PLAN = [
    ("00-price.mp4", 0.0, 2.27, True,  "", ""),
    ("01-ext.mp4",   0.3, 1.5,  False, "獨棟兩層・整棟包下", "Private 2-storey house"),
    ("02-living.mp4",0.0, 1.4,  False, "客廳・沙發床", "Living room · sofa bed"),
    ("04-ih.mp4",    0.2, 1.4,  False, "IH 雙口爐・全套廚具", "IH stove · full cookware"),
    ("06-bath.mp4",  0.3, 1.4,  False, "乾濕分離衛浴", "Wet & dry bathroom"),
    ("09-big2.mp4",  0.1, 1.5,  False, "雙人房・電視・冷暖氣", "Double room · TV · A/C"),
    ("10-small1.mp4",0.1, 1.4,  False, "單人房", "Single room"),
    ("12-wc2.mp4",   0.4, 1.4,  False, "每層一廁・TOTO", "2 TOTO smart toilets"),
    ("14-outro.mp4", 3.2, 3.4,  True,  "", ""),
]
outs, tl, t = [], [], 0.0
for i, (f, ss, d, voice, zh, en) in enumerate(PLAN):
    o = work / f"{i:02d}.mp4"
    a = "volume=1" if voice else "volume=0"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ss), "-t", str(d), "-i", str(segs / f),
                    "-vf", "fps=30", "-af", f"{a},aresample=48000", "-c:v", "libx264", "-preset", "slow", "-crf", "15",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ac", "2", str(o)], check=True)
    real = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(o)],
                                capture_output=True, text=True).stdout)
    tl.append({"src": f, "start": round(t, 2), "end": round(t + real, 2), "voice": voice, "zh": zh, "en": en})
    outs.append(o); t += real
(work / "list.txt").write_text("".join(f"file '{p.name}'\n" for p in outs))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(work / "list.txt"),
                "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", str(proj / "inputs" / "story-base.mp4")], check=True)
# 音樂＋人聲（人聲時音樂自動壓低）
skill = proj.parents[1] / ".claude/skills/footage-reel/scripts/make-bgm.py"
subprocess.run(["python3", str(skill), f"{t:.2f}", str(proj / "inputs" / "story-bgm.wav")], check=True)
graph = ("[0:a]highpass=f=100,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1:g=2,"
         "acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=1.5,asplit=2[v][sc];"
         "[1:a]volume=0.4,aresample=48000[m];[m][sc]sidechaincompress=threshold=0.03:ratio=8:attack=40:release=450[md];"
         "[v][md]amix=inputs=2:normalize=0,alimiter=limit=0.89[a]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(proj / "inputs" / "story-base.mp4"), "-i", str(proj / "inputs" / "story-bgm.wav"),
                "-filter_complex", graph, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                str(proj / "inputs" / "story-mix.mp4")], check=True)
(proj / "story.json").write_text(json.dumps({"duration": round(t, 2), "timeline": tl}, ensure_ascii=False, indent=1))
for s in tl:
    print(f"{s['start']:5.2f}–{s['end']:5.2f}  {s['src']:15s} {s['zh']}")
print(f"完成：inputs/story-mix.mp4，總長 {t:.2f} 秒")
