# 把 9 段錄音去頭尾靜音、統一音量、稍微加速，算出每段長度
import subprocess, json, sys
P = sys.argv[1]; TEMPO = float(sys.argv[2]) if len(sys.argv) > 2 else 1.12
O = "/tmp/emc-vo"; import os; os.makedirs(O, exist_ok=True)
GAP = 0.15
durs = []
for n in range(1, 10):
    out = f"{O}/v{n}.wav"
    af = ("silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.05,areverse,"
          "silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.05,areverse,"
          f"atempo={TEMPO},loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,apad=pad_dur={GAP}")
    subprocess.run(["ffmpeg","-y","-v","error","-i",f"{P}/inputs/vo-{n}.m4a","-af",af,"-ac","1",out], check=True)
    d = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out],capture_output=True,text=True).stdout)
    durs.append(round(d, 3))
json.dump(durs, open(f"{P}/storyboard/voice-timing.json","w"))
print(durs, sum(durs))
