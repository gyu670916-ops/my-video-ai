#!/usr/bin/env python3
"""把使用者的實拍片段與照片剪成一支 1080x1920、30fps、無聲的背景影片（inputs/bg.mp4）。
用法：python3 build-bg.py <素材資料夾> <yunet.onnx>
路人臉部馬賽克：MOSAIC 列出的片段會跑 mosaic.py（YuNet 臉部偵測模型，從 opencv_zoo 下載）。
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
# 每個畫面（S1…S13）的素材；同一畫面有兩段時用比例分。
# ("v", 素材, 起點秒, 畫面編號, 比例)；("p", 照片, 畫面編號, 比例, 動作)
PLAN = [
    ("v", "IMG_7894", 0.0, 1, 1.0),
    ("v", "11302026182856376", 0.8, 2, 1.0),   # 城堡投影（村莊人潮太多，馬賽克效果差）
    ("v", "IMG_7867", 0.0, 3, 1.0),
    ("v", "IMG_7870", 0.0, 4, 1.0),
    ("v", "IMG_7995", 0.0, 5, 1.0),
    ("p", "0394566d-image", 6, 1.0, "pan"),      # 達摩牆：由本人橫移到大達摩
    ("p", "73740499-image", 7, 1.0, "zoom"),     # 咖哩
    ("v", "IMG_8028", 0.5, 8, 1.0),
    ("v", "IMG_8044", 7.0, 9, 0.56),
    ("v", "IMG_8035", 1.0, 9, 0.44),
    ("v", "IMG_8050", 0.3, 10, 0.5),
    ("p", "817962b1-image", 10, 0.5, "zoom"),    # PIER 41
    ("v", "11302026182856376", 5.3, 11, 1.0),
    ("v", "IMG_1277", 0.0, 12, 1.0),
    ("v", "11302026180431622", 0.0, 13, 1.0),
]

# 畫面時間：有配音就用 storyboard/voice-lines.json（每句一個畫面），否則用無聲版 timing
VL = PROJ / "storyboard/voice-lines.json"
if VL.exists():
    vl = json.load(open(VL))
    starts = [0.0] + [l["start"] - 0.08 for l in vl["lines"][1:]]
    SCENES = [round(b - a, 3) for a, b in zip(starts, starts[1:] + [vl["total"]])]
else:
    lines = json.load(open(PROJ / "storyboard/timing/lines.json"))
    lines = lines if isinstance(lines, list) else lines["lines"]
    starts = [0.0] + [l["start"] - 0.15 for l in lines[1:]]
    end = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(PROJ / "inputs/silent.m4a")], capture_output=True, text=True).stdout)
    SCENES = [round(b - a, 3) for a, b in zip(starts, starts[1:] + [end])]
print("畫面秒數", SCENES)

def vdur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 str(p)], capture_output=True, text=True).stdout)

MODEL = sys.argv[2]
# 片段編號 → mosaic.py 參數（使用者本人用 --keep 保留不打）
MOSAIC = {
    0: [],
    2: [],
    7: ["--ymin", "1150", "--maxsize", "60"],
    8: [],
    13: ["--keep", "0,300,560,1000"],
    14: [],
}

def is_hdr(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=color_transfer", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    return "b67" in r.stdout or "2084" in r.stdout

TONEMAP = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
           "tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,")
FIT = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
ENC = ["-an", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS)]

segs = []
cum = 0.0
for i, item in enumerate(PLAN):
    final_seg = TMP / f"s{i:02d}.mp4"
    out = TMP / f"s{i:02d}_raw.mp4"
    if item[0] == "v":
        _, key, ss, sc, frac = item
        src = find(key)
        dur = SCENES[sc - 1] * frac
        use = min(dur, vdur(src) - ss - 0.05)
        nfr = round((cum + dur) * FPS) - round(cum * FPS); cum += dur
        speed = dur / use
        vf = (TONEMAP if is_hdr(src) else "") + f"setpts=(PTS-STARTPTS)*{speed:.5f},fps={FPS},tpad=stop_mode=clone:stop_duration=0.3," + FIT + ",format=yuv420p"
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", f"{use:.3f}", "-i", str(src),
               "-vf", vf, "-frames:v", str(nfr)] + ENC + [str(out)]
    else:
        _, key, sc, frac, move = item
        src = find(key)
        dur = SCENES[sc - 1] * frac
        n = round((cum + dur) * FPS) - round(cum * FPS); cum += dur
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
    if i in MOSAIC:
        subprocess.run([sys.executable, str(Path(__file__).parent / "mosaic.py"), MODEL, str(out), str(final_seg)] + MOSAIC[i], check=True)
    else:
        out.replace(final_seg)
    segs.append(final_seg)
    print(f"s{i:02d} ok", key)

lst = TMP / "list.txt"
lst.write_text("".join(f"file '{s.name}'\n" for s in segs))
final = PROJ / "inputs" / "bg.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c", "copy", "-movflags", "+faststart", str(final)], check=True)
print("完成", final)
