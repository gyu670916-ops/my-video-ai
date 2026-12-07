#!/usr/bin/env python3
"""把使用者的實拍片段與照片剪成一支 1080x1920、30fps、無聲的背景影片（inputs/bg.mp4）。
用法：python3 build-bg.py <素材資料夾>
素材檔名用原始檔名的結尾比對（例如 IMG_7894.mov、IMG_6330.jpeg 的上傳檔）。"""
import subprocess, sys, json, glob, os
from pathlib import Path

SRC = Path(sys.argv[1])
PROJ = Path(__file__).resolve().parents[1]
TMP = PROJ / "inputs" / "_seg"
TMP.mkdir(parents=True, exist_ok=True)
W, H, FPS = 1080, 1920, 30

def find(key):
    m = [p for p in SRC.iterdir() if key in p.name]
    assert len(m) == 1, (key, m)
    return m[0]

# (素材, 起點秒, 使用秒數, 輸出秒數) ；照片：('photo', 檔, 輸出秒數, 動作)
PLAN = [
    ("v", "IMG_7894", 0.0, 2.2667, 2.45),
    ("v", "11302026175634402", 0.9, 2.74, 2.74),
    ("v", "IMG_7867", 0.0, 1.58, 2.97),
    ("v", "IMG_7870", 0.0, 1.33, 2.08),
    ("v", "IMG_7995", 0.0, 2.16, 2.97),
    ("p", "0394566d-image", 2.30, "pan"),      # 達摩牆：由本人橫移到大達摩
    ("p", "73740499-image", 2.07, "zoom"),     # 咖哩
    ("v", "IMG_8028", 0.5, 2.08, 2.08),
    ("v", "IMG_8044", 7.0, 1.30, 1.30),
    ("v", "IMG_8035", 1.0, 1.00, 1.00),
    ("v", "IMG_8050", 0.3, 1.50, 1.50),
    ("p", "817962b1-image", 1.47, "zoom"),     # PIER 41
    ("v", "11302026182856376", 4.5, 2.30, 2.30),
    ("v", "IMG_1277", 0.0, 3.41, 3.41),
    ("v", "11302026180431622", 0.0, 3.78, 4.37),
]

def is_hdr(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=color_transfer", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    return "b67" in r.stdout or "2084" in r.stdout

TONEMAP = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
           "tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,")
FIT = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
ENC = ["-an", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS)]

segs = []
for i, item in enumerate(PLAN):
    out = TMP / f"s{i:02d}.mp4"
    if item[0] == "v":
        _, key, ss, use, dur = item
        src = find(key)
        speed = dur / use
        vf = (TONEMAP if is_hdr(src) else "") + f"setpts=(PTS-STARTPTS)*{speed:.5f},fps={FPS}," + FIT + ",format=yuv420p"
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", f"{use:.3f}", "-i", str(src),
               "-vf", vf, "-t", f"{dur:.3f}"] + ENC + [str(out)]
    else:
        _, key, dur, move = item
        src = find(key)
        n = round(dur * FPS)
        if move == "pan":
            # 2576x1932 橫式照片 → 縮放成高 1920，橫移裁切 1080 寬
            # 寬 2560；本人約在 x 300–1000，大達摩約在 x 1250–2350
            x0, x1 = 120, 1440
            vf = (f"scale=-2:{H},crop={W}:{H}:x='{x0}+({x1}-{x0})*(n/{n-1})*(n/{n-1})*(3-2*n/{n-1})':y=0,"
                  "setsar=1,format=yuv420p")
            cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}",
                   "-i", str(src), "-vf", vf, "-frames:v", str(n)] + ENC + [str(out)]
        else:
            vf = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
                  f"zoompan=z='1+0.08*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},"
                  "setsar=1,format=yuv420p")
            cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", str(src), "-vf", vf,
                   "-frames:v", str(n)] + ENC + [str(out)]
    subprocess.run(cmd, check=True)
    segs.append(out)
    print(f"s{i:02d} ok", key)

lst = TMP / "list.txt"
lst.write_text("".join(f"file '{s.name}'\n" for s in segs))
final = PROJ / "inputs" / "bg.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c", "copy", "-movflags", "+faststart", str(final)], check=True)
print("完成", final)
