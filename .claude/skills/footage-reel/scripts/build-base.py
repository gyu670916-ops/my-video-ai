"""把 edl.json 的片段剪下、穩定、調色、接成一支 1080x1920／30fps 的底片 inputs/base.mp4。

用法：python3 .claude/skills/footage-reel/scripts/build-base.py projects/<名稱> <原始影片資料夾>
原始影片檔名需含 IMG_<編號>.mov。輸出的 timeline.json 給 composition 對時間用。
"""
import json, subprocess, sys, glob, os
from pathlib import Path

proj = Path(sys.argv[1]).resolve()
src_dir = Path(sys.argv[2])
work = proj / "inputs" / "segs"
work.mkdir(parents=True, exist_ok=True)
edl = json.loads((proj / "edl.json").read_text(encoding="utf-8"))["segments"]

def find(n):
    m = glob.glob(str(src_dir / f"*IMG_{n}.mov"))
    if not m:
        sys.exit(f"找不到 IMG_{n}.mov")
    return m[0]

# 調色：暖一點的木質色調、微 S 曲線、輕微銳化與暗角
GRADE = ("eq=contrast=1.05:saturation=1.10:gamma=1.04:brightness=0.012,"
         "colorbalance=rs=0.02:bs=-0.03:rm=0.035:gm=0.005:bm=-0.035:rh=0.01:bh=-0.02,"
         "curves=all='0/0.025 0.25/0.235 0.75/0.775 1/0.985',"
         "unsharp=5:5:0.55:5:5:0,vignette=angle=PI/7")
FIT = "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920"

timeline, t, outs = [], 0.0, []
for i, s in enumerate(edl):
    f = find(s["src"])
    dur = s["out"] - s["in"]
    sp = s.get("speed", 1.0)
    out = work / f"{i:02d}-{s['id']}.mp4"
    trf = work / f"{i:02d}.trf"
    trim = f"trim={s['in']}:{s['out']},setpts=PTS-STARTPTS"
    # 1) 偵測晃動
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f, "-vf",
                    f"{trim},vidstabdetect=shakiness=6:accuracy=12:result={trf}", "-f", "null", "-"], check=True)
    hold = s.get("hold", 0)
    v = (f"{trim},vidstabtransform=input={trf}:smoothing=18:optzoom=1:zoomspeed=0.2,"
         f"{FIT},{GRADE},setpts=PTS/{sp},fps=30")
    if hold:
        v += f",tpad=stop_mode=clone:stop_duration={hold}"
    total = dur / sp + hold
    if s["speech"]:
        a = (f"atrim={s['in']}:{s['out']},asetpts=PTS-STARTPTS,highpass=f=90,afftdn=nf=-25,"
             f"loudnorm=I=-15:TP=-1.5:LRA=9,afade=t=in:d=0.03,afade=t=out:st={dur-0.05:.2f}:d=0.05")
    else:
        a = f"atrim={s['in']}:{s['out']},asetpts=PTS-STARTPTS,volume=0.06,atempo={max(sp,0.5)}"
    a += f",aresample=48000,apad=whole_dur={total:.3f},atrim=0:{total:.3f}"
    ins = ["-i", f]
    graph = f"[0:v]{v}[v];[0:a]{a}[a]"
    if s.get("vo"):
        # 重錄的旁白（inputs/voN-n.wav，已降噪＋音量統一）：原音壓到很小當環境音，旁白疊上去
        vo = proj / "inputs" / s["vo"]
        at = int(s.get("vo_at", 0) * 1000)
        ins += ["-i", str(vo)]
        vlen = s["vo_out"] - s["vo_in"]
        graph = (f"[0:v]{v}[v];"
                 f"[0:a]atrim={s['in']}:{s['out']},asetpts=PTS-STARTPTS,volume=0.04,atempo={max(sp,0.5)},aresample=48000,"
                 f"apad=whole_dur={total:.3f},atrim=0:{total:.3f}[amb];"
                 f"[1:a]atrim={s['vo_in']}:{s['vo_out']},asetpts=PTS-STARTPTS,aresample=48000,"
                 f"afade=t=in:d=0.015,afade=t=out:st={vlen-0.02:.3f}:d=0.02,adelay={at}|{at},"
                 f"apad=whole_dur={total:.3f},atrim=0:{total:.3f}[vo];"
                 f"[amb][vo]amix=inputs=2:normalize=0,atrim=0:{total:.3f}[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex",
                    graph, "-map", "[v]", "-map", "[a]",
                    "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ac", "2", str(out)], check=True)
    real = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)],
                                capture_output=True, text=True).stdout)
    timeline.append({"id": s["id"], "start": round(t, 3), "end": round(t + real, 3), "sub": s.get("sub")})
    outs.append(out)
    print(f"{s['id']:8s} {t:6.2f} → {t+real:6.2f}")
    t += real

lst = work / "list.txt"
lst.write_text("".join(f"file '{p.name}'\n" for p in outs))  # 只接這次產生的片段
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", str(proj / "inputs" / "base.mp4")], check=True)
(proj / "timeline.json").write_text(json.dumps({"duration": round(t, 3), "segments": timeline}, ensure_ascii=False, indent=1))
print(f"完成：inputs/base.mp4，總長 {t:.2f} 秒")
