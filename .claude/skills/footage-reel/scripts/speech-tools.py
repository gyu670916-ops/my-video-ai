"""口播工具（faster-whisper large-v3）。

python3 speech-tools.py clips  <wav資料夾>                 每支原始影片：逐字時間點＋音量圖（找停頓、贅字）
python3 speech-tools.py verify <projects/名稱>  <wav資料夾>  剪輯表每段口播重新辨識，確認沒切到字
python3 speech-tools.py vo     <projects/名稱>  <錄音檔...>   重錄旁白：辨識內容、找說話起訖，並產生 inputs/voN-n.wav
python3 speech-tools.py final  <影片.mp4>                    成品整支重新聽寫，對照每句位置

注意：
- 自動辨識會聽錯台灣口音（例：「乾濕」→「看似」、「有找」→「油棗」）。聽起來不對時，
  用 initial_prompt 放「預期的句子」再辨識一次；兩次都對得上才算確認。
- 辨識是「確認」用的，字幕以使用者說的為準。
"""
import json, sys, wave, subprocess, shutil
from pathlib import Path
import numpy as np

_model = None
def model():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel("large-v3", device="cpu", compute_type="int8")
    return _model

def load(path, sr=16000):
    p = Path(path)
    ok = False
    if p.suffix.lower() == ".wav":
        w = wave.open(str(p)); ok = w.getframerate() == sr and w.getnchannels() == 1 and w.getsampwidth() == 2; w.close()
    if not ok:  # 不是 16k 單聲道就先轉檔，避免讀錯取樣率
        tmp = Path("/tmp") / (p.parent.name + "-" + p.stem + "-16k.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(p), "-ac", "1", "-ar", str(sr), str(tmp)], check=True)
        p = tmp
    w = wave.open(str(p))
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768

def asr(a, prompt="以下是繁體中文。", words=False):
    a = a / max(1e-3, np.abs(a).max()) * 0.9
    segs, _ = model().transcribe(a, language="zh", beam_size=5, temperature=0, initial_prompt=prompt, word_timestamps=words)
    return list(segs)

def speech_span(a, sr=16000):
    h = sr // 50
    r = np.array([np.sqrt(np.mean(a[i:i + h] ** 2)) for i in range(0, len(a) - h, h)])
    db = 20 * np.log10(r + 1e-7)
    idx = np.where(db > np.percentile(db, 10) + 12)[0]
    return (idx[0] * 0.02, (idx[-1] + 1) * 0.02) if len(idx) else (0, len(a) / sr)

def cmd_clips(d):
    for f in sorted(Path(d).glob("*.wav")):
        a = load(f)
        ws = [(round(x.start, 2), x.word) for s in asr(a, words=True) for x in (s.words or [])]
        h = 1600
        db = 20 * np.log10(np.array([np.sqrt(np.mean(a[i:i + h] ** 2)) for i in range(0, len(a) - h, h)]) + 1e-6)
        bar = "".join("#" if v > np.median(db) + 8 else "." for v in db)
        print(f"{f.stem}: {''.join(w for _, w in ws)}\n  字：{ws}\n  音量（每格 0.1 秒）：{bar}\n")

def cmd_verify(proj, wavdir):
    edl = json.loads((Path(proj) / "edl.json").read_text(encoding="utf-8"))["segments"]
    for s in edl:
        if s.get("vo"):
            a = load(Path(proj) / "inputs" / s["vo"])
            a = a[int(s["vo_in"] * 16000):int(s["vo_out"] * 16000)]
        elif s.get("speech"):
            a = load(Path(wavdir) / f"{s['src']}.wav")[int(s["in"] * 16000):int(s["out"] * 16000)]
        else:
            continue
        a = np.concatenate([np.zeros(8000, np.float32), a, np.zeros(8000, np.float32)])
        got = "".join(x.text for x in asr(a))
        print(f"{s['id']:8s} 聽到：{got}  ｜ 字幕：{(s.get('sub') or [''])[0]}")

def cmd_vo(proj, files):
    inp = Path(proj) / "inputs"; inp.mkdir(parents=True, exist_ok=True)
    n = 1 + max([int(p.stem[2:].split("-")[0]) for p in inp.glob("vo*-n.wav")] or [0])
    for f in files:
        a = load(f)
        st, en = speech_span(a)
        text = "".join(x.text for x in asr(a))
        out = inp / f"vo{n}-n.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(f), "-af",
                        "highpass=f=90,afftdn=nf=-25,loudnorm=I=-15:TP=-1.5:LRA=9", "-ar", "48000", "-ac", "1", str(out)], check=True)
        shutil.copy(f, inp / f"vo{n}{Path(f).suffix}")
        print(f"{out.name}: 「{text}」 說話 {st:.2f}–{en:.2f} 秒 → 建議 vo_in={max(0, st - 0.08):.2f} vo_out={en + 0.12:.2f}")
        n += 1

def cmd_final(mp4):
    for s in asr(load(mp4)):
        print(f"{s.start:6.2f}–{s.end:6.2f}  {s.text}")

if __name__ == "__main__":
    c = sys.argv[1]
    {"clips": lambda: cmd_clips(sys.argv[2]), "verify": lambda: cmd_verify(sys.argv[2], sys.argv[3]),
     "vo": lambda: cmd_vo(sys.argv[2], sys.argv[3:]), "final": lambda: cmd_final(sys.argv[2])}[c]()
