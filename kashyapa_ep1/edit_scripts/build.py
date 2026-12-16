import subprocess, sys, os, json, importlib.util
R="/tmp/claude-0/s/469972092056/scratchpad"
spec=importlib.util.spec_from_file_location("edl", R+"/scripts/edl.py"); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
EDL=m.EDL
LOUD={0:-29.8,1:-30.6,2:-23.7,3:-26.7,4:-20.7,5:-24.0,6:-19.4,7:-23.1,8:-23.6,9:-22.5,10:-26.2,11:-27.0,12:-20.7,13:-26.8,14:-32.7,15:-24.8,16:-27.1,17:-26.0,18:-27.2,19:-23.1,20:-22.1,21:-19.7,22:-18.9,23:-27.5,24:-25.0,25:-26.8,26:-25.9,27:-17.9,28:-24.2,29:-26.8,30:-20.5,31:-20.7,32:-23.2,33:-28.7,34:-23.0,35:-23.9,36:-25.3,37:-24.8,38:-29.0,39:-34.0}
def src(c):
    n=int(c[1:]); return f"{R}/conf/{c}.mkv" if n<18 else f"{R}/dl/{c}.mp4"
def gain(c):
    return max(-4.0, min(7.0, (-24.0-LOUD[int(c[1:])])*0.7))
def fr(t): return round(t*24)
def run(cmd):
    r=subprocess.run(cmd,stdin=subprocess.DEVNULL,capture_output=True,text=True)
    if r.returncode: print(" ".join(cmd)); print(r.stderr[-1500:]); sys.exit(1)
ENC=["-c:v","libx264","-preset","fast","-crf","14","-g","24","-pix_fmt","yuv420p","-r","24","-c:a","pcm_s16le","-ar","48000","-ac","2"]
def render(i, row, prev, nxt, force=False):
    c,a,b,o=row; out=f"{R}/segs/s{i:03d}.mkv"
    key=json.dumps([c,a,b,{k:v for k,v in o.items() if k!="note"}, bool(prev), bool(nxt)])
    kf=out+".key"
    n=fr(b)-fr(a); D=n/24
    if not force and os.path.exists(out) and os.path.exists(kf) and open(kf).read()==key: return out,n
    fi=o.get("fi",0); fo=o.get("fo",0)
    vf=[]; cmd=["ffmpeg","-nostdin","-v","error","-y"]
    if c=="BLACK":
        cmd+=["-f","lavfi","-t",f"{D}","-i","color=c=black:s=1920x1080:r=24","-f","lavfi","-t",f"{D}","-i","anullsrc=r=48000:cl=stereo"]
        v="[0:v]format=yuv420p"; au="[1:a]anull"
    else:
        cmd+=["-ss",f"{fr(a)/24:.5f}","-t",f"{D+0.5:.5f}","-i",src(c)]
        ac,aa=o.get("a",(c,a))
        cmd+=["-ss",f"{fr(aa)/24:.5f}","-t",f"{D+0.5:.5f}","-i",src(ac)]
        v="[0:v]fps=24,scale=1920:1080:flags=lanczos,setsar=1,unsharp=5:5:0.3,format=yuv420p"
        # audio micro-fades unless contiguous with neighbour in same source
        afi = 0 if prev else 0.04; afo = 0 if nxt else 0.04
        if fi: afi=fi
        if fo: afo=fo
        if o.get("afo"): afo=o["afo"]
        au=f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain(ac):.2f}dB,apad,atrim=0:{D:.5f}"
        if afi: au+=f",afade=t=in:st=0:d={afi}"
        if afo: au+=f",afade=t=out:st={D-afo:.5f}:d={afo}"
    if fi: v+=f",fade=t=in:st=0:d={fi}"
    if fo: v+=f",fade=t=out:st={D-fo:.5f}:d={fo}"
    fc=v+"[v0];"
    if "ov" in o:
        png,t0,t1=o["ov"]; cmd+=["-loop","1","-t",f"{D}","-i",f"{R}/gfx/{png}"]
        fc+=f"[2:v]format=rgba,fade=t=in:st={t0}:d=1.0:alpha=1,fade=t=out:st={t1-1.0}:d=1.0:alpha=1[ov];[v0][ov]overlay=0:0:format=auto,format=yuv420p[v];"
    else: fc+="[v0]null[v];"
    fc+=au+"[a]"
    cmd+=["-filter_complex",fc,"-map","[v]","-map","[a]","-frames:v",str(n)]+ENC+[out]
    run(cmd); open(kf,"w").write(key); return out,n
def main():
    segs=[]
    for i,row in enumerate(EDL):
        c,a,b,o=row
        prev = i>0 and bool(EDL[i-1][3].get("cont"))
        nxt = bool(o.get("cont"))
        f,n=render(i,row,prev,nxt); segs.append([f,n,o.get("x",0)])
        print(i,c,a,b,n,flush=True)
    # fold dissolves
    units=[]; i=0
    while i<len(segs):
        f,n,x=segs[i]; j=i
        while x:
            g,n2,x2=segs[j+1]; out=f"{R}/segs/x{i:03d}_{j+1:03d}.mkv"; d=round(x*24)/24
            run(["ffmpeg","-nostdin","-v","error","-y","-i",f,"-i",g,"-filter_complex",
                 f"[0:v][1:v]xfade=transition=fade:duration={d}:offset={n/24-d:.5f},format=yuv420p[v];[0:a][1:a]acrossfade=d={d}:c1=tri:c2=tri[a]",
                 "-map","[v]","-map","[a]"]+ENC+[out])
            f=out; n=n+n2-round(x*24); x=x2; j+=1
        units.append((f,n,i,j)); i=j+1
    with open(f"{R}/out/list.txt","w") as L:
        for f,n,_,_ in units: L.write(f"file '{f}'\n")
    # timeline report (24p and 25p times)
    t=0; rep=[]
    k=0
    for (f,n,i,j) in units:
        tt=t
        for q in range(i,j+1):
            c,a,b,o=EDL[q]; rep.append((tt/24, q, c, a, b, o.get("note","")))
            tt+=segs[q][1]-(round(segs[q][2]*24) if segs[q][2] else 0)
        t+=n
    json.dump(dict(frames=t, rows=rep), open(f"{R}/out/timeline.json","w"))
    print("TOTAL 24p: %.1fs = %d:%02d ; at 25p: %d:%02d"%(t/24, t/24//60, t/24%60, t/25//60, t/25%60))
main()
