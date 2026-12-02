"""自製背景音樂（原創、免授權問題）：80 BPM 輕鬆電鋼琴 lo-fi，Cmaj7–Am7–Fmaj7–G6 循環。
用法：python3 .claude/skills/footage-reel/scripts/make-bgm.py <秒數> projects/<名稱>/inputs/bgm.wav
"""
import sys, wave
import numpy as np

SR = 48000
dur = float(sys.argv[1])
out = sys.argv[2]
bpm = 80
beat = 60 / bpm
bar = beat * 4
n = int(SR * (dur + 2))
L = np.zeros(n); R = np.zeros(n)
rng = np.random.default_rng(7)

def midi(m): return 440 * 2 ** ((m - 69) / 12)

def ep(freq, length, vel=0.18):
    """電鋼琴：基音＋泛音，快起音、指數衰減、輕微顫音"""
    t = np.arange(int(SR * length)) / SR
    env = np.exp(-t * 1.6) * (1 - np.exp(-t * 300))
    trem = 1 + 0.06 * np.sin(2 * np.pi * 4.5 * t)
    s = (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 3)
         + 0.12 * np.sin(2 * np.pi * 3 * freq * t) * np.exp(-t * 5))
    return vel * s * env * trem

def add(sig, start, pan=0.0):
    i = int(start * SR)
    if i >= n:
        return
    j = min(n, i + len(sig))
    L[i:j] += sig[: j - i] * (1 - pan) * 0.7
    R[i:j] += sig[: j - i] * (1 + pan) * 0.7

chords = [[48, 55, 59, 64, 67], [45, 52, 55, 60, 64], [41, 48, 52, 57, 64], [43, 50, 52, 59, 62]]  # Cmaj7 Am7 Fmaj7 G6
melody = [76, 74, 72, 71, 72, 69, 67, 69]
nbars = int(np.ceil((dur + 2) / bar))
for b in range(nbars):
    c = chords[b % 4]
    t0 = b * bar
    for k, m in enumerate(c):  # 和弦輕輕分解
        add(ep(midi(m), bar * 1.2, 0.07 if m > 50 else 0.10), t0 + k * 0.03, pan=(k - 2) * 0.15)
    add(ep(midi(c[1] + 12), beat * 1.5, 0.05), t0 + beat * 2.5, pan=0.3)
    if b % 2 == 1:  # 簡單的高音旋律
        mm = melody[(b // 2) % 4 * 2: (b // 2) % 4 * 2 + 2]
        add(ep(midi(mm[0]), beat * 2, 0.05), t0 + beat * 0.5, pan=-0.2)
        add(ep(midi(mm[1]), beat * 2, 0.045), t0 + beat * 2.5, pan=-0.2)
    for q in range(4):  # 鼓：輕 kick、軟 snare、hi-hat
        tq = t0 + q * beat
        if q in (0, 2):
            t = np.arange(int(SR * 0.25)) / SR
            add(0.22 * np.sin(2 * np.pi * (55 + 60 * np.exp(-t * 30)) * t) * np.exp(-t * 14), tq)
        if q in (1, 3):
            t = np.arange(int(SR * 0.18)) / SR
            nz = rng.standard_normal(len(t))
            add(0.045 * nz * np.exp(-t * 22), tq)
        for h in (0, 0.5):
            t = np.arange(int(SR * 0.05)) / SR
            nz = np.diff(rng.standard_normal(len(t) + 1))
            add(0.012 * nz * np.exp(-t * 80), tq + h * beat, pan=0.4)

# 柔化高頻（簡單低通）＋一點黑膠底噪
def lp(x, a=0.18):
    # 一階低通（用 scipy 沒有時的向量化近似：多次移動平均）
    k = 9
    y = x.copy()
    for _ in range(2):
        y = np.convolve(y, np.ones(k) / k, mode="same")
    return y
L = lp(L); R = lp(R)
crackle = (rng.random(n) > 0.9993) * rng.standard_normal(n) * 0.02
L += crackle; R += crackle
L = L[: int(SR * dur)]; R = R[: int(SR * dur)]
fade = int(SR * 2.0)
ramp = np.linspace(1, 0, fade); L[-fade:] *= ramp; R[-fade:] *= ramp
fin = int(SR * 0.4); L[:fin] *= np.linspace(0, 1, fin); R[:fin] *= np.linspace(0, 1, fin)
pk = max(np.abs(L).max(), np.abs(R).max())
st = (np.stack([L, R], 1) / pk * 0.8 * 32767).astype(np.int16)
w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
print("ok", out, dur)
