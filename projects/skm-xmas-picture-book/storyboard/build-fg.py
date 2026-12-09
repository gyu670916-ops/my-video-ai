#!/usr/bin/env python3
"""「人在字前面」：從 inputs/bg.mp4 指定秒數，用 MODNet（Apache-2.0，Hugging Face Xenova/modnet）
把人物摳出來，輸出透明背景的 composition/fg-<n>.webm，疊在字卡上面。
用法：python3 storyboard/build-fg.py（在專案資料夾執行；模型會下載到 inputs/models/）"""
import os, subprocess, numpy as np, cv2, onnxruntime as ort
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
M = "inputs/models/modnet.onnx"
if not os.path.exists(M):
    os.makedirs("inputs/models", exist_ok=True)
    subprocess.run(["curl", "-sSL", "-o", M, "https://huggingface.co/Xenova/modnet/resolve/main/onnx/model.onnx"], check=True)
sess = ort.InferenceSession(M, providers=["CPUExecutionProvider"])
W, H, IW, IH = 1080, 1920, 512, 896
RANGES = [(0.0, 3.0), (21.0, 24.0)]   # 開場、荳荳比 YA

def matte(rgb):
    x = cv2.resize(rgb, (IW, IH), interpolation=cv2.INTER_AREA).astype(np.float32) / 127.5 - 1
    a = sess.run(None, {"input": x.transpose(2, 0, 1)[None]})[0][0, 0]
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
    return np.clip((a - 0.08) / 0.84, 0, 1)   # 去掉淡淡的雜訊、邊緣收緊一點

for i, (s, e) in enumerate(RANGES, 1):
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(s), "-i", "inputs/bg.mp4", "-t", str(e - s),
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "30",
                            "-i", "-", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-auto-alt-ref", "0", "-b:v", "6M",
                            "-deadline", "good", "-cpu-used", "4", f"composition/fg-{i}.webm"], stdin=subprocess.PIPE)
    prev, k = None, 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        rgb = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        a = matte(rgb)
        if prev is not None: a = 0.7 * a + 0.3 * prev   # 減少邊緣閃爍
        prev = a
        enc.stdin.write(np.dstack([rgb, (a * 255).astype(np.uint8)]).tobytes()); k += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f"fg-{i}.webm：{k} 格（{s}–{e} 秒）")
