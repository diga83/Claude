import subprocess, sys, json, os
R="/tmp/claude-0/s/469972092056/scratchpad"
S="curves=all='0/0 0.07/0.04 0.25/0.225 0.5/0.505 0.75/0.795 1/0.985'"   # lower blacks + gentle S
SC="selectivecolor=correction_method=absolute"
L={
 # terracotta / dust / gold: keep warm, cool only the deep shadows for separation
 "earth":   f"{S},{SC}:blacks='0.06 0 -0.06 0.05':neutrals='0.025 0 -0.02 0':reds='-0.04 0.02 0.03 0':yellows='-0.02 0.01 0.03 0',eq=saturation=1.03",
 # chalk white / vermilion / emerald: neutral whites, cooler mids, richer greens, warm skin protected
 "capital": f"{S},colortemperature=temperature=7400:mix=0.55,{SC}:whites='0.02 0 -0.10 0':neutrals='0.04 0 -0.05 0':blacks='0.06 0 -0.05 0.05':greens='0.12 -0.06 0.10 0.04':reds='-0.06 0.04 0.05 0':yellows='-0.02 0.02 0.02 0',eq=saturation=1.04",
 # slate / teal / indigo
 "indigo":  f"{S},colorbalance=rs=-0.07:bs=0.09:rm=-0.035:bm=0.05:rh=-0.01:bh=0.02,{SC}:blacks='0.05 0 -0.04 0.0':greens='0.10 0 -0.10 0',eq=saturation=0.82:brightness=0.015",
 # dusk skies: pull magenta/violet to slate blue, warm peach horizon
 "dusk":    f"{S},{SC}:magentas='0.30 -0.72 0.0 0':blues='0.15 -0.35 0.05 0':neutrals='0.03 -0.05 0 0':whites='-0.03 0.03 0.10 0':blacks='0.06 0 -0.05 0.05':reds='-0.03 0 0.04 0',colorbalance=rh=0.03:bh=-0.04:rm=-0.01:bm=0.0",
}
KASH=",colorbalance=rs=-0.035:bs=0.05:rm=-0.008:bm=0.012,eq=contrast=1.04:saturation=0.93"   # cooler, harder
MOGG=",colorbalance=rm=0.02:bm=-0.025:rh=0.025:bh=-0.03"                                      # golden
G={0:"capital",1:"capital",2:"capital",3:"earth",4:"earth",6:"earth",8:"capital+m",9:"dusk+m",10:"dusk+m",11:"capital+k",
   13:"indigo",14:"indigo",15:"indigo",16:"earth",17:"earth",18:"dusk",19:"dusk",20:"dusk",21:"capital",22:"capital",23:"capital+k",
   24:"earth",25:"earth+k",26:"earth+k",27:"earth",28:"capital",29:"earth+m",30:"indigo"}
def flt(i):
    g=G.get(i)
    if not g: return "null"
    b,_,m=g.partition("+"); return L[b]+(KASH if m=="k" else MOGG if m=="m" else "")
def run(c): 
    r=subprocess.run(c,stdin=subprocess.DEVNULL,capture_output=True,text=True)
    if r.returncode: print(r.stderr[-800:]); sys.exit(1)
N=32
if sys.argv[1]=="test":
    for i in range(N):
        if i not in G: continue
        run(["ffmpeg","-nostdin","-v","error","-y","-ss","0.8","-i",f"{R}/tsegs/s{i:03d}.mkv","-frames:v","1","-filter_complex",
             f"[0:v]scale=480:270,split[o][x];[x]{flt(i)}[y];[o][y]hstack,drawtext=text='{i} {G[i]}':x=4:y=4:fontsize=14:fontcolor=yellow:box=1:boxcolor=black@0.6",f"{R}/chk/g{i:02d}.jpg"])
    ids=sorted(G); 
    for k in range(0,len(ids),14):
        part=ids[k:k+14]; ins=[]
        for i in part: ins+=["-i",f"{R}/chk/g{i:02d}.jpg"]
        run(["ffmpeg","-nostdin","-v","error","-y"]+ins+["-filter_complex","".join(f"[{j}:v]" for j in range(len(part)))+f"vstack=inputs={len(part)}",f"{R}/chk/grade{k//14}.jpg"])
else:
    with open(f"{R}/out/glist.txt","w") as Lf:
        for i in range(N):
            out=f"{R}/gsegs/s{i:03d}.mkv"
            run(["ffmpeg","-nostdin","-v","error","-y","-i",f"{R}/tsegs/s{i:03d}.mkv","-vf",flt(i)+",format=yuv420p","-c:v","libx264","-preset","fast","-crf","13","-g","24","-r","24","-c:a","copy",out])
            Lf.write(f"file '{out}'\n")
    print("graded")
