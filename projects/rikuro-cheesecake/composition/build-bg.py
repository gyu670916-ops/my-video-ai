import subprocess, sys, os
U="/root/.claude/uploads/75090549-ed13-59f1-8fed-5540da644512/"
F={n:U+f for f in os.listdir(U) if f.endswith('.mov') for n in [f.split('-')[1][4:8]]}
OUT=sys.argv[1]; W=os.path.dirname(OUT)+"/seg"; os.makedirs(W,exist_ok=True)
# (clip, start, src_dur, speed, out_dur)
# 35 秒版：每段長度以影格計（30fps），累加剛好等於各畫面的換場點
f=lambda n: n/30
segs=[("8794",1.5,None,1.0,f(122)),
("8786",0.0,None,1.0,f(140)),
("8788",0.0,1.685,0.6,f(84)),("8789",0.0,None,0.6,f(37)),
("8794",0.0,1.5,0.45,f(99)),
("8790",0.0,1.885,0.744,f(76)),("8791",0.0,None,0.744,f(51)),
("FREEZE8787",0.3,None,None,f(191)),
("8795",0.0,2.5,0.75,f(99)),
("8792",0.3,None,1.0,f(57)),
("8794",6.5,None,1.0,f(94))]
total=sum(s[4] for s in segs); print("total",total)
V="scale=1080:1920,setsar=1,fps=30,format=yuv420p"
parts=[]
for i,(c,st,sd,sp,od) in enumerate(segs):
    o=f"{W}/{i:02d}.mp4"
    fa=f"afade=t=in:d=0.08,afade=t=out:st={od-0.08:.3f}:d=0.08,volume=1.0"
    if c.startswith("FREEZE"):
        src=F[c[6:]]
        # still frame + slow zoom 1.45->1.6 centered on signs (540,870); audio from 8794 ambience
        n=int(od*30)
        vf=(f"scale=2160:3840,zoompan=z='1.45+0.15*on/{n}':x='1080-iw/zoom/2':y='1740-ih/zoom/2':d={n}:s=1080x1920:fps=30,setsar=1,format=yuv420p")
        cmd=["ffmpeg","-v","error","-y","-ss",str(st),"-i",src,"-ss","0","-t",str(od),"-i",F["8794"],
             "-filter_complex",f"[0:v]trim=end_frame=1,{vf}[v];[1:a]{fa}[a]","-map","[v]","-map","[a]","-t",str(od)]
    else:
        src=F[c]; tdur=sd if sd else od*sp
        vf=f"setpts=(PTS-STARTPTS)/{sp},{V}"
        af=(f"atempo={sp}," if sp!=1 else "")+fa
        if sp<0.5: af=f"atempo=0.5,atempo={sp/0.5},"+fa
        cmd=["ffmpeg","-v","error","-y","-ss",str(st),"-t",str(tdur+0.05),"-i",src,"-filter_complex",
             f"[0:v]{vf}[v];[0:a]aresample=48000,{af}[a]","-map","[v]","-map","[a]","-t",str(od)]
    cmd+=["-c:v","libx264","-preset","fast","-crf","18","-c:a","aac","-ar","48000","-ac","2",o]
    subprocess.run(cmd,check=True); parts.append(o)
open(W+"/list.txt","w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",W+"/list.txt",
 "-af",f"loudnorm=I=-28:TP=-3,afade=t=out:st={total-1.5:.3f}:d=1.5","-c:v","copy","-c:a","aac",OUT],check=True)
