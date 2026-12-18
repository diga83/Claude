import sys, json, subprocess, numpy as np
sys.path.insert(0,"/tmp/claude-0/s/469972092056/scratchpad/voices/lib")
import sitts
R="/tmp/claude-0/s/469972092056/scratchpad"
# (cue start, slot end, voice, semitones, base length, text, who)
L=[(0.70,2.60,"roshan",0,1.0,"මේක හැදුවේ කවුද?","young man"),
 (2.75,4.90,"sanjaya",-2,1.10,"බය වුණු රජෙක්","old monk"),
 (5.10,7.10,"sanjaya",-2,1.10,"තමන්ගේ සහෝදරයට, කියලා කියනවා.","old monk"),
 (15.05,17.00,"sanjaya",-2,1.08,"රජුට පුතුන් දෙදෙනෙක් හිටියා.","old monk (narration)"),
 (17.75,19.68,"sanjaya",-2,1.08,"බාලයා බිසවගේ දරුවා.","old monk (narration)"),
 (19.80,21.30,"sanjaya",0,1.0,"මේ හැමදේම ඔබේ.","King Dhatusena"),
 (21.50,23.60,"sanjaya",-2,1.10,"වැඩිමලා එහෙම නෙවෙයි.","old monk (narration)"),
 (33.15,34.60,"nipunika",2,0.95,"තාත්තා ඇයි එහෙම කළේ?","child Moggallana"),
 (34.85,36.05,"roshan",-1.5,1.0,"ඔහු හරස් වුණා.","young Kashyapa"),
 (42.95,45.35,"sanjaya",0,1.0,"මොග්ගල්ලාන වැඩ කටයුතු මෙහෙයවාවි.","King Dhatusena"),
 (47.30,48.74,"roshan",-1.5,1.0,"රජතුමාගේ කැමැත්ත පරිදි.","Kashyapa"),
 (52.45,55.50,"roshan",0.5,1.0,"මම රජ වුණාම, ඔබ හැමදේම හදාවි.","Moggallana")]
def trim(w,th=0.01):
    idx=np.where(np.abs(w)>th)[0]; return w[max(0,idx[0]-400):idx[-1]+2500]
rep=[]; ins=[]; fc=[]
for k,(t0,t1,v,st,ln,text,who) in enumerate(L):
    slot=t1-t0
    for _ in range(3):
        rom,w=sitts.tts(v,text,length=ln); w=trim(w); d=len(w)/22050
        if d<=slot: break
        ln=max(0.78, ln*slot/d*0.98)
    w=w/ (np.sqrt((w**2).mean())+1e-9) * 10**(-24/20)      # level each line to about -24 dBFS RMS
    p=f"{R}/voices/lines/l{k+1:02d}.wav"; sitts.save(p,w)
    rep.append(dict(n=k+1,start=t0,dur=round(d,2),slot=round(slot,2),fits=bool(d<=slot+0.05),voice=v,semitones=st,who=who,roman=rom))
    ins+=["-i",p]
    fc.append(f"[{k}:a]aresample=48000,rubberband=pitch={2**(st/12):.5f},highpass=f=70,adelay={int(t0*1000)}:all=1[v{k}]")
fc.append("".join(f"[v{k}]" for k in range(len(L)))+f"amix=inputs={len(L)}:normalize=0,apad,atrim=0:63.48,aformat=channel_layouts=stereo[a]")
r=subprocess.run(["ffmpeg","-nostdin","-v","error","-y"]+ins+["-filter_complex",";".join(fc),"-map","[a]","-c:a","pcm_s24le",f"{R}/out/si_voice.wav"],stdin=subprocess.DEVNULL,capture_output=True,text=True)
print(r.stderr[-600:])
json.dump(rep,open(f"{R}/out/si_lines.json","w"),ensure_ascii=False,indent=1)
for x in rep: print(x["n"],x["start"],x["dur"],"/",x["slot"],"OK" if x["fits"] else "LONG",x["voice"],x["who"],"|",x["roman"])
