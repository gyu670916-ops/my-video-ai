#!/usr/bin/env python3
"""路人臉部馬賽克：用 YuNet 偵測每一格的臉，前後各延續幾格避免閃爍，打方格馬賽克。
用法：python3 mosaic.py <yunet.onnx> <輸入.mp4> <輸出.mp4> [--keep x0,y0,x1,y1 ...]
--keep：臉的中心落在這個範圍內就不打（使用者本人）。座標以 1080x1920 為準。"""
import argparse, subprocess
import cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("model"); ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--keep", nargs="*", default=[])
ap.add_argument("--hold", type=int, default=5, help="偵測到的臉前後各延續幾格")
ap.add_argument("--score", type=float, default=0.55)
ap.add_argument("--maxsize", type=float, default=9999, help="比這個大的偵測框當誤判")
ap.add_argument("--ymin", type=float, default=0, help="臉中心高於這條線（y 比較小）當誤判")
ap.add_argument("--extra", nargs="*", default=[], help="固定加馬賽克的範圍 x0,y0,x1,y1,f0,f1（格數）")
a = ap.parse_args()
keeps = [tuple(map(int, k.split(","))) for k in a.keep]
extras = [tuple(map(int, k.split(","))) for k in a.extra]

cap = cv2.VideoCapture(a.src)
frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(f)
h, w = frames[0].shape[:2]
det = cv2.FaceDetectorYN.create(a.model, "", (w, h), a.score, 0.3, 5000)
det2 = cv2.FaceDetectorYN.create(a.model, "", (w * 2, h * 2), a.score, 0.3, 5000)

boxes = []
for f in frames:
    found = []
    for d, s, img in ((det, 1, f), (det2, 2, cv2.resize(f, (w * 2, h * 2)))):  # 原尺寸＋放大兩倍（抓遠處小臉）
        _, faces = d.detect(img)
        if faces is None: continue
        for x, y, bw, bh, *_ in faces:
            x, y, bw, bh = x / s, y / s, bw / s, bh / s
            cx, cy = x + bw / 2, y + bh / 2
            if max(bw, bh) > a.maxsize or cy < a.ymin: continue
            if any(k[0] <= cx <= k[2] and k[1] <= cy <= k[3] for k in keeps): continue
            found.append((cx, cy, bw, bh))
    boxes.append(found)

def pixelate(img, cx, cy, bw, bh):
    s = max(bw, bh) * 1.6
    x0, y0 = int(max(0, cx - s / 2)), int(max(0, cy - s * 0.55))
    x1, y1 = int(min(w, cx + s / 2)), int(min(h, cy + s * 0.6))
    if x1 - x0 < 4 or y1 - y0 < 4: return
    roi = img[y0:y1, x0:x1]
    n = max(3, int(min(x1 - x0, y1 - y0) / max(6, s / 7)))
    small = cv2.resize(roi, (n, max(3, int(n * (y1 - y0) / (x1 - x0)))), interpolation=cv2.INTER_LINEAR)
    img[y0:y1, x0:x1] = cv2.resize(small, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST)

p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                      "-r", "30", "-i", "-", "-an", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                      "-pix_fmt", "yuv420p", a.dst], stdin=subprocess.PIPE)
total = 0
for i, f in enumerate(frames):
    out = f.copy()
    for j in range(max(0, i - a.hold), min(len(frames), i + a.hold + 1)):
        for b in boxes[j]:
            pixelate(out, *b)
    for x0, y0, x1, y1, f0, f1 in extras:
        if f0 <= i <= f1: pixelate(out, (x0 + x1) / 2, (y0 + y1) / 2 / 1.0, (x1 - x0) / 1.6, (y1 - y0) / 1.6)
    total += len(boxes[i])
    p.stdin.write(out.tobytes())
p.stdin.close(); p.wait()
print(f"{a.src}: {len(frames)} 格，偵測 {total} 個臉次")
