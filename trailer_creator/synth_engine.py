"""Synthesis engine for the trailer creator.

This file is executed inside a namespace prepared by score.py, which sets:
    sr (sample rate), T (length in seconds), SEED
Everything here is plain numpy: additive synthesis, simple envelopes, a noise-burst reverb.
Instruments are approximations, not samples.
"""
import numpy as np, wave
f32=np.float32; N=int(sr*T); rng=np.random.default_rng(SEED); SA=110.0
R={'S':1,'R':9/8,'G':5/4,'P':3/2,'D':5/3}
def deg(s):
    o=1.0
    while s.endswith("'"): o*=2; s=s[:-1]
    while s.endswith("."): o/=2; s=s[:-1]
    return R[s]*o
# two buses: 0 = everything up to the stop before the title, 1 = the title and credit
BUS=[(np.zeros((N,2),f32),np.zeros((N,2),f32)) for _ in range(2)]; cur=[0]
def addn(sig,tn,pan=0.5,g=1.0,d=1.0,s=1.0):
    """place a mono signal at time tn (seconds); d = dry level, s = reverb send"""
    dry,snd=BUS[cur[0]]; i=int(tn*sr)
    if i>=N or i<0: return
    sig=sig[:N-i].astype(f32); l=np.cos(pan*np.pi/2)*g; r=np.sin(pan*np.pi/2)*g
    dry[i:i+len(sig),0]+=sig*(l*d); dry[i:i+len(sig),1]+=sig*(r*d); snd[i:i+len(sig),0]+=sig*(l*s); snd[i:i+len(sig),1]+=sig*(r*s)
mp=lambda x:x; mpc=lambda x:x

# ---------------- instruments ----------------
def add(sig,t0,pan=0.5,g=1.0,d=1.0,s=1.0):           # place at SOURCE-film time (skipped if that moment was cut)
    tn=mp(t0)
    if tn is not None: addn(sig,tn,pan,g,d,s)
def tt(d): return np.arange(int(max(d,0.01)*sr))/sr
def env(t,d,att,rel): return np.minimum(1,t/att)*np.minimum(1,np.maximum(0,d-t)/rel)
def sus(fn,st,en,g,att,rel,pan=0.5,d=0.9,s=0.7):     # sustained layer from source st..en, rendered on the new timeline
    a=mpc(st); b=min(mpc(en),T) if en<1e5 else T
    if b-a>0.5: addn(fn(b-a,att,rel),a,pan,g,d,s)
# ================= instruments =================
def pluck(f,d=4.5):
    t=tt(d); s=np.zeros_like(t)
    for k in range(1,18):
        a=(1/k**0.9)*(1+1.5*np.exp(-((k-7)/3.5)**2))
        s+=a*np.sin(2*np.pi*k*f*t*(1+0.0002*k))*np.exp(-t*(0.45+0.06*k))*(1-np.exp(-t*(40/k)))
    return s/8
def padf(freqs):
    def f(d,att,rel):
        t=tt(d); s=np.zeros_like(t)
        for fr in freqs:
            for det in (-4,3):
                ff=fr*2**(det/1200)
                for k in range(1,7): s+=np.sin(2*np.pi*k*ff*t+rng.uniform(0,6.28))/k**1.8
        return s*env(t,d,att,rel)/len(freqs)/2*(1+0.08*np.sin(2*np.pi*0.25*t))
    return f
def stringsf(freqs,bright=1.35):                      # bowed ensemble (cello / sarangi-like)
    def f(d,att,rel):
        t=tt(d); s=np.zeros_like(t)
        for fr in freqs:
            for det in (-6,0,5):
                vib=1+0.0035*np.sin(2*np.pi*(5+0.3*rng.random())*t+rng.uniform(0,6.28))*np.minimum(1,t/1.5)
                ph=2*np.pi*np.cumsum(fr*2**(det/1200)*vib)/sr+rng.uniform(0,6.28)
                for k in range(1,min(13,int(5000/fr))): s+=np.sin(k*ph)/k**bright
        return s*env(t,d,att,rel)/len(freqs)/3*0.5
    return f
def choirf(freqs):                                    # wordless "aah" choir
    def f(d,att,rel):
        t=tt(d); s=np.zeros_like(t)
        for fr in freqs:
            for det in (-7,0,6):
                vib=1+0.004*np.sin(2*np.pi*(5.2+0.4*rng.random())*t+rng.uniform(0,6.28))*np.minimum(1,t/2)
                ph=2*np.pi*np.cumsum(fr*2**(det/1200)*vib)/sr+rng.uniform(0,6.28)
                for k in range(1,int(3600/fr)+1):
                    x=k*fr; w=0.06+np.exp(-((x-650)/110)**2)+0.7*np.exp(-((x-1080)/140)**2)+0.3*np.exp(-((x-2650)/220)**2)
                    s+=w*np.sin(k*ph)/k**0.4
        return s*env(t,d,att,rel)/len(freqs)/3*0.35
    return f
def brassf(freqs):                                    # low brass swell: brightness opens with loudness
    def f(d,att,rel):
        t=tt(d); e=env(t,d,att,rel); s=np.zeros_like(t)
        for fr in freqs:
            for det in (-3,3):
                ph=2*np.pi*fr*2**(det/1200)*t+rng.uniform(0,6.28)
                for k in range(1,15): s+=np.sin(k*ph)/k*np.exp(-k/(1.5+6.5*e))
        return s*e/len(freqs)/2*0.9
    return f
def cosmicf(d,att,rel):                               # deep space drone
    t=tt(d); sub=np.sin(2*np.pi*55*t)+0.7*np.sin(2*np.pi*55.22*t)+0.45*np.sin(2*np.pi*82.5*t)+0.3*np.sin(2*np.pi*27.5*t)
    nz=np.convolve(rng.standard_normal(len(t)),np.hanning(1600)/800,'same')*(0.6+0.4*np.sin(2*np.pi*0.07*t))
    glass=np.sin(2*np.pi*880*t)*(0.5+0.5*np.sin(2*np.pi*0.11*t))**2+np.sin(2*np.pi*1320.7*t)*(0.5+0.5*np.sin(2*np.pi*0.083*t+2))**2+0.6*np.sin(2*np.pi*1760*t)*(0.5+0.5*np.sin(2*np.pi*0.061*t+4))**2
    return (0.22*sub+0.5*nz+0.012*glass)*env(t,d,att,rel)
def flute(notes,base=SA*4):
    d=sum(n[1] for n in notes)+0.4; t=tt(d); f=np.zeros_like(t); pos=0
    for dg,du in notes: f[int(pos*sr):]=base*deg(dg); pos+=du
    lf=np.log(f); k=int(0.09*sr); ker=np.hanning(k); ker/=ker.sum()
    lf=np.convolve(np.pad(lf,(k//2,k-k//2-1),'edge'),ker,'valid'); f=np.exp(lf)
    f[:int(0.08*sr)]*=2**(np.linspace(-0.5,0,int(0.08*sr))/12)
    vib=1+0.006*np.sin(2*np.pi*5.3*t)*np.minimum(1,t/0.8)
    ph=2*np.pi*np.cumsum(f*vib)/sr
    e=np.minimum(1,t/0.12)*np.minimum(1,np.maximum(0,(d-t))/0.5)
    pos=0
    for dg,du in notes:
        i0=int(pos*sr); L=len(e[i0:i0+int(0.06*sr)]); e[i0:i0+L]*=np.linspace(0.75,1,L); pos+=du
    noise=np.convolve(rng.standard_normal(len(t)),np.ones(12)/12,'same')
    return ((np.sin(ph)+0.32*np.sin(2*ph)+0.1*np.sin(3*ph)+0.04*np.sin(4*ph))*e+0.05*noise*e)*0.5
def santoor(f):
    t=tt(1.8); s=np.zeros_like(t)
    for det in (0,4):
        ff=f*2**(det/1200)
        for k in range(1,9): s+=np.sin(2*np.pi*k*ff*t)*np.exp(-t*(2.2+0.9*k))/k**0.7
    s+=0.3*rng.standard_normal(len(t))*np.exp(-t*400)
    return s*0.16
def arp(t0,degs,step=0.17,base=220,g=1.0):
    for i,dg in enumerate(degs): add(santoor(base*deg(dg)),t0+i*step,0.3+0.4*((i%3)/2),g*(0.75+0.25*rng.random()))
UP=["S","G","P","S'","G'","P'","S''"]; DN=UP[::-1]; WAVE=["S'","P","G'","S'","P'","G'","S''","P'"]
def veena(f,d=3.0,bend=0.7):
    t=tt(d); fr=f*2**(-bend*np.exp(-t*14)/12); ph=2*np.pi*np.cumsum(fr)/sr; s=np.zeros_like(t)
    for k in range(1,15): s+=np.sin(k*ph)*np.exp(-t*(0.8+0.2*k))/k**0.75*(1+0.6*np.exp(-((k-5)/2.5)**2))
    s+=0.25*rng.standard_normal(len(t))*np.exp(-t*300)
    return s*0.2
def veena_line(t0,notes,base=220,g=1.0):
    pos=0
    for dg,du in notes: add(veena(base*deg(dg),min(3.2,du+1.6)),t0+pos,0.42,g); add(veena(base*deg(dg)/2,min(3.2,du+1.6),0.3),t0+pos,0.6,g*0.45); pos+=du
def bigdrum(g=1.0):
    t=tt(1.4); f=48+45*np.exp(-t*18); ph=2*np.pi*np.cumsum(f)/sr
    return (np.sin(ph)*np.exp(-t*3.2)+0.5*np.sin(2*ph)*np.exp(-t*7)+0.35*rng.standard_normal(len(t))*np.exp(-t*60))*g
def frame(g=1.0):                                     # soft low frame drum
    t=tt(1.0); f=62+22*np.exp(-t*25); ph=2*np.pi*np.cumsum(f)/sr
    return (np.sin(ph)*np.exp(-t*5.5)+0.25*np.sin(2*ph)*np.exp(-t*10)+0.08*rng.standard_normal(len(t))*np.exp(-t*80))*g*0.8
def heart(g=1.0):                                     # pakhawaj-style heartbeat: lub-dub
    t=tt(1.3); out=np.zeros_like(t)
    for off,a in ((0,1.0),(0.27,0.7)):
        tt_=np.maximum(t-off,0); f=40+30*np.exp(-tt_*22); ph=2*np.pi*np.cumsum(f)/sr
        out+=a*(t>=off)*(np.sin(ph)*np.exp(-tt_*4.5)+0.4*np.sin(2.4*ph)*np.exp(-tt_*12))
    return out*g
def dhin(f=SA,g=1.0):
    t=tt(0.6); ph=2*np.pi*f*t*(1+0.03*np.exp(-t*30))
    return (np.sin(ph)+0.4*np.sin(2.01*ph)+0.2*np.sin(3.02*ph))*np.exp(-t*7)*g*0.6
def na(g=1.0):                                        # muted mridangam stroke
    t=tt(0.2); return (np.sin(2*np.pi*SA*4*t)+0.5*np.sin(2*np.pi*SA*6.02*t))*np.exp(-t*45)*g*0.28+0.08*g*rng.standard_normal(len(t))*np.exp(-t*110)
def bell(f0,g=1.0,d=3.0,dec=1.5):
    t=tt(d); s=np.zeros_like(t)
    for r_,a in ((1,1),(2.76,0.6),(5.4,0.4),(8.93,0.25),(1.003,0.7)):
        if f0*r_<20000: s+=a*np.sin(2*np.pi*f0*r_*t)*np.exp(-t*(dec+0.5*r_))
    return s*g*0.12
def ghanta(t0,g=1.0): add(bell(SA*4,g,6.0,0.55),t0,0.5,1.0); add(bell(SA*6,g*0.5,5.0,0.7),t0,0.5,1.0)   # temple bell
def bl(t0,m=16,g=.7): add(bell(SA*m,g),t0,0.4+0.2*rng.random())
def conch(t0,d=3.2,g=1.0,f0=SA*2):
    t=tt(d); f=f0*2**((-60*np.exp(-t*6))/1200)*(1+0.004*np.sin(2*np.pi*4.5*t))
    ph=2*np.pi*np.cumsum(f)/sr; s=sum(a*np.sin(k*ph) for k,a in ((1,1),(2,0.7),(3,0.45),(4,0.3),(5,0.15),(6,0.08)))
    add((s+0.25*np.convolve(rng.standard_normal(len(t)),np.ones(20)/20,'same'))*env(t,d,0.35,0.9)*0.22,t0,0.45,g)
def swell(t0,d,g=0.5):
    t=tt(d); add(np.convolve(rng.standard_normal(len(t)),np.ones(30)/30,'same')*(t/d)**2.5*env(t,d,0.01,0.05),t0,0.5,g)
PD,PS=0.85,0.5; beat=0.625
def drum(g,t0): add(bigdrum(g),t0,0.5,1,PD,PS)
def fdrum(g,t0): add(frame(g),t0,0.5,1,PD,PS)
pat=[('d',0),('n',0.5),('n',0.75),('d',1.0),('n',1.5),('d',2.0),('n',2.5),('n',2.75),('n',3.0),('d',3.5)]
def groove(a,b,g):
    bar=0
    while a+bar*2.5<b:
        for kind,bt in pat:
            t0=a+bar*2.5+bt*beat
            if t0>=b: break
            fade=min(1,(t0-a)/5+0.25)*min(1,(b-t0)/2.5+0.25)
            if kind=='d': add(dhin(SA,0.6*g*fade),t0,0.4,1,PD,PS)
            else: add(na(0.55*g*fade),t0,0.7,1,PD,PS)
        bar+=1
def build(a,b,top=1.0):
    k=0; t0=a
    while t0<b:
        g=(0.35+0.65*(t0-a)/(b-a))*top
        if k%2==0: fdrum(g,t0)
        else: add(dhin(SA,g*0.8),t0,0.4,1,PD,PS)
        add(na(g*0.5),t0+beat/2,0.7,1,PD,PS)
        k+=1; t0+=beat
A1,E2,A2,B2,Cs3,E3,Fs3,A3,Cs4,E4=55,82.5,110,123.75,137.5,165,183.33,220,275,330

P=lambda s:[(x,float(y)) for x,y in (z.split(':') for z in s.split())]
MAJ=[A2,E3,A3,Cs4,E4]
def fl(t0,s,g=.9): addn(flute(P(s)),t0,0.6,g)
def subdrop(t0,g=1.0,d=1.6):
    t=tt(d); f=30+65*np.exp(-t*4); addn(np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*2.2)*np.minimum(1,t/0.01),t0,0.5,g,1.0,0.2)
def drip(t0,g=1.0):
    t=tt(0.5); f=700+900*np.exp(-t*45); x=np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*22)*0.5
    for k,(dt,gg) in enumerate(((0,1.0),(0.31,.3),(0.62,.12))): addn(x,t0+dt,0.4+0.1*k,g*gg,0.5,1.3)
def thunder(t0,g=1.0,d=5.0):
    t=tt(d); nz=rng.standard_normal(len(t)); k=np.exp(-np.arange(int(0.02*sr))/(0.004*sr)); low=np.convolve(nz,k/k.sum(),'same')
    k2=np.hanning(900); rum=np.convolve(nz,k2/k2.sum(),'same')*6
    addn((low*np.exp(-t*9)*0.8+rum*np.exp(-t*0.9)*(0.6+0.4*np.sin(2*np.pi*3.1*t+rng.uniform(0,6)))*np.minimum(1,t/0.08))*0.5,t0,0.3+0.4*rng.random(),g,0.9,0.9)
def creak(t0,d=1.3,g=1.0):                         # ship-timber groan
    t=tt(d); f=62+14*np.sin(2*np.pi*0.9*t)+6*np.sin(2*np.pi*7*t); ph=2*np.pi*np.cumsum(f)/sr
    s=sum(np.sin(k*ph)/k for k in range(1,9))*(0.6+0.4*np.sign(np.sin(2*np.pi*23*t)))
    addn(s*env(t,d,0.08,0.4)*0.35,t0,0.5,g,0.9,0.6)
def tanp(a_,b_,g):
    i=0; t0=a_
    while t0<b_: addn(pl[i%4],t0,0.35+0.1*(i%4),g,0.5,0.4); i+=1; t0+=0.95
pl=[pluck(f) for f in (SA*1.5,SA*2,SA*2,SA)]

# ---------- epic instruments ----------
def braam(t0,d=2.6,g=1.0,root=55.0):
    t=tt(d); e=np.minimum(1,t/0.035)*np.exp(-t*(2.2/d))*np.minimum(1,(d-t)/0.25); s=np.zeros_like(t)
    for f,a in ((root,1.0),(root*1.5,0.7),(root*2,0.8),(root*3,0.35)):
        for det in (-13,-4,5,12):
            ph=2*np.pi*f*2**(det/1200)*t*(1-0.004*t/d)+rng.uniform(0,6.28)
            for k in range(1,int(min(26,1500/f))+1): s+=a*np.sin(k*ph)/k**0.95
    s=np.tanh(s*0.5)*e; addn(s*0.5,t0,0.5,g,0.9,0.8); addn(np.sin(2*np.pi*root/2*t)*e*0.5,t0,0.5,g,1.0,0.1)
def taiko(g,t0):
    addn(bigdrum(g),t0,0.5,1,0.9,0.6); addn(frame(g*0.9),t0+0.004,0.35,1,0.8,0.6); addn(frame(g*0.8),t0+0.009,0.65,1,0.8,0.6)
def riser(t0,d,g=0.7):
    t=tt(d); f=180*(8.0)**(t/d); s=np.sin(2*np.pi*np.cumsum(f)/sr)*0.25+np.convolve(rng.standard_normal(len(t)),np.ones(14)/14,'same')
    addn(s*(t/d)**2.4*env(t,d,0.01,0.03)*0.6,t0,0.5,g,0.8,0.8)
def whoosh(t0,d=0.7,g=0.6):
    t=tt(d); nz=np.diff(rng.standard_normal(len(t)+1)); addn(nz*(t/d)**3*env(t,d,0.01,0.02)*0.5,t0-d,0.5,g,0.8,0.6)
CH_={'A':(110.0,[A2,E3,A3,Cs4,E4]),'F':(91.67,[91.67,137.5,183.33,220.0,275.0]),'E':(82.5,[82.5,123.75,165.0,247.5,330.0])}
PROG=['A','F','E','A']
_st={}
def stac(f):
    k=round(f,2)
    if k not in _st: _st[k]=stringsf([f],1.15)(0.27,0.012,0.15)
    return _st[k]
def ostinato(a_,b_,g0,g1,prog=PROG,hi=False):
    n=int(round((b_-a_)/0.125))
    for i in range(n):
        t0=a_+i*0.125; r=CH_[prog[int((t0-a_)//2)%len(prog)]][0]; idx=i%8
        note=[r,r,r*1.5,r,r,r*1.5,r,r*2][idx]*2; g=(g0+(g1-g0)*i/n)*(1.0 if idx in (0,4) else 0.72)
        addn(stac(note),t0,0.38,g,0.9,0.5); addn(stac(note/2),t0,0.62,g*0.6,0.9,0.4)
        if hi: addn(stac(note*2),t0,0.5,g*0.45,0.9,0.5)
def chords(a_,b_,g0,g1,prog=PROG,brass=0.0,choir=0.0):
    n=int(round((b_-a_)/2))
    for i in range(n):
        t0=a_+i*2; c=CH_[prog[i%len(prog)]]; g=g0+(g1-g0)*i/max(1,n-1)
        sus(stringsf(c[1],1.2),t0,min(t0+2.25,b_+0.03),g,0.25,0.3 if t0+2.25<b_ else 0.03)
        if brass: sus(brassf([c[0]/2,c[0]*0.75,c[0]]),t0,min(t0+2.25,b_+0.03),g*brass,0.3,0.3 if t0+2.25<b_ else 0.03)
        if choir: sus(choirf(c[1][1:]),t0,min(t0+2.25,b_+0.03),g*choir,0.2,0.3 if t0+2.25<b_ else 0.03)
def cymbal(t0,d=1.8,g=1.0):
    t=tt(d+1.5); nz=np.diff(rng.standard_normal(len(t)+1)); e=np.where(t<d,(t/d)**2.2,np.exp(-(t-d)*3.0))
    addn((nz*0.5+sum(np.sin(2*np.pi*f*t+rng.uniform(0,6))*0.12 for f in (3140,4270,5390,6810,8230)))*e*0.35,t0,0.5,g,0.8,0.7)

# ---- presets shared by the trailer bodies ----
def hit(t,g=1.0,br=True):
    taiko(1.1+0.6*g,t); subdrop(t,0.5+0.7*g)
    if br: braam(t,2.0,0.45+0.5*g)
def build(a,b,g0=0.4,g1=1.0,hi=False,brass=0.6,choir=0.0,prog=None):
    pr=prog or PROG; ostinato(a,b,g0,g1,pr,hi=hi); chords(a,b,min(1,g0+0.1),g1,pr,brass=brass,choir=choir)
    n=int((b-a)/0.5)
    for i in range(1,n):
        g=g0+(g1-g0)*i/n
        (fdrum(0.5+0.4*g,a+i*0.5) if g<0.7 else taiko(0.6+0.4*g,a+i*0.5))
        if g>=0.8: addn(na(0.7),a+i*0.5+0.25,0.7,1,0.85,0.5)
def calm(a,b,g=0.4,tan=0.45):
    tanp(a,b,tan); sus(padf([A1,A2,Cs3,E3,Fs3]),a,b,g,min(2.0,(b-a)/3),min(1.5,(b-a)/3))
def title(TT,TC,big=True,theme=True):
    cur[0]=1
    if big: taiko(1.8,TT); braam(TT,4.6,.9); subdrop(TT,1.3,2.6)
    ghanta(TT+(0 if big else 0.3),.9 if big else .7)
    sus(stringsf(MAJ,1.25),TT,TC+0.3,1.0 if big else 0.7,0.15 if big else 1.2,2.5); sus(choirf([A2,A3,Cs4,E4]),TT,TC+0.3,0.8 if big else 0.45,0.3 if big else 1.5,2.5)
    if theme: fl(TT+1.3,"S:.5 R:.5 G:1.5 P:.9 G:.5 S:.9",.85)
    sus(padf([A1,A2,E3]),TC,T-0.1,0.5,0.4,min(3.0,T-TC-0.5)); ghanta(TC+0.2,.4)
    cur[0]=0

# ---- extra instruments and ten ensemble styles for the fast-beat trailers ----
_c={}
def cache(key,fn):
    if key not in _c: _c[key]=fn()
    return _c[key]
def piano(f,v=1.0,d=1.8):
    def mk():
        t=tt(d); s=np.zeros_like(t); B=0.0004
        for k in range(1,13):
            fk=f*k*np.sqrt(1+B*k*k)
            if fk>9000: break
            s+=np.sin(2*np.pi*fk*t+0.3*k)*(1/k**1.1)*(0.7*np.exp(-t*(2.2+0.9*k))+0.3*np.exp(-t*(0.9+0.2*k)))
        return s*np.minimum(1,t/0.003)*0.22+0.15*rng.standard_normal(len(t))*np.exp(-t*500)
    return cache(('pn',round(f,1)),mk)*v
def sitar(f,v=1.0,d=1.6):
    def mk():
        t=tt(d); s=np.zeros_like(t)
        for k in range(1,22):
            if f*k>9000: break
            s+=np.sin(2*np.pi*k*f*t*(1+0.0003*k))*(1/k**0.6)*(1+1.2*np.exp(-((k-9)/4)**2))*np.exp(-t*(1.6+0.16*k))*(1-0.6*np.exp(-t*(60/k)))
        return s*0.07+0.2*rng.standard_normal(len(t))*np.exp(-t*350)
    return cache(('si',round(f,1)),mk)*v
def tab_na(g=1.0,f=440.0,ring=0.16):
    t=tt(0.45); return ((np.sin(2*np.pi*f*t)+0.6*np.sin(2*np.pi*2*f*t)+0.35*np.sin(2*np.pi*3*f*t))*np.exp(-t/ring)*0.3+0.25*rng.standard_normal(len(t))*np.exp(-t*220))*g
def tab_ge(g=1.0):
    t=tt(0.5); f=62+48*(1-np.exp(-t*14)); return (np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*7)+0.3*np.sin(4*np.pi*np.cumsum(f)/sr)*np.exp(-t*14))*g*0.8
def tab_ka(g=1.0):
    t=tt(0.12); return (rng.standard_normal(len(t))*np.exp(-t*90)*0.5+np.sin(2*np.pi*900*t)*np.exp(-t*120)*0.3)*g
def dhol_lo(g=1.0):
    t=tt(0.5); f=58+30*np.exp(-t*30); return (np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*9)+0.3*rng.standard_normal(len(t))*np.exp(-t*90))*g
def dhol_hi(g=1.0):
    t=tt(0.14); nz=np.diff(rng.standard_normal(len(t)+1)); return (nz*np.exp(-t*70)*0.5+np.sin(2*np.pi*420*t)*np.exp(-t*55)*0.5)*g*0.8
def kick(g=1.0):
    t=tt(0.35); f=45+90*np.exp(-t*40); return (np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*10)+0.3*rng.standard_normal(len(t))*np.exp(-t*400))*g
def snare(g=1.0):
    t=tt(0.25); nz=np.diff(rng.standard_normal(len(t)+1)); return (nz*np.exp(-t*22)*0.55+np.sin(2*np.pi*190*t)*np.exp(-t*30)*0.5)*g*0.8
def hat(g=1.0,dec=90):
    t=tt(0.12); nz=np.diff(np.diff(rng.standard_normal(len(t)+2))); return nz*np.exp(-t*dec)*0.22*g
def clap(g=1.0):
    t=tt(0.25); nz=np.diff(rng.standard_normal(len(t)+1)); e=sum(np.exp(-np.maximum(t-o,0)*120)*(t>=o) for o in (0,0.012,0.026))+0.6*np.exp(-t*18); return nz*e*0.22*g
def tick(g=1.0,hi=True):
    t=tt(0.05); f=2600 if hi else 1900; return (np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*1.5*t))*np.exp(-t*160)*0.35*g
def timp(f,g=1.0):
    t=tt(1.2); ph=2*np.pi*f*t*(1+0.02*np.exp(-t*25)); return (np.sin(ph)+0.45*np.sin(1.5*ph)+0.25*np.sin(2*ph))*np.exp(-t*3.5)*g*0.7+0.3*g*rng.standard_normal(len(t))*np.exp(-t*120)
def sbass(f,d=0.3,g=1.0,bright=1.0):
    t=tt(d); e=np.exp(-t*(6/max(d,0.1))); s=np.zeros_like(t)
    for k in range(1,22):
        if f*k>5000: break
        s+=np.sin(2*np.pi*k*f*t)/k*np.exp(-k/(1.5+9*bright*e))
    return s*np.minimum(1,t/0.004)*np.minimum(1,(d-t)/0.02)*0.5*g
def synth(f,d=0.18,g=1.0):
    def mk():
        t=tt(d+0.2); s=sum(np.sin(2*np.pi*k*f*t)/k for k in range(1,16,2) if f*k<8000); return s*np.exp(-t*(3/d))*np.minimum(1,t/0.003)*0.25
    return cache(('sy',round(f,1),d),mk)*g
def pizz(f,g=1.0):
    def mk():
        t=tt(0.6); s=sum(np.sin(2*np.pi*k*f*t)*np.exp(-t*(7+2.2*k))/k**0.8 for k in range(1,10) if f*k<7000); return s*0.3
    return cache(('pz',round(f,1)),mk)*g
def reed(notes,base=440.0,g=1.0):                       # nadaswaram / shehnai-like double reed
    d=sum(n[1] for n in notes)+0.25; t=tt(d); f=np.zeros_like(t); pos=0
    for dg,du in notes: f[int(pos*sr):]=base*deg(dg); pos+=du
    lf=np.log(f); k=int(0.05*sr); ker=np.hanning(k); ker/=ker.sum(); f=np.exp(np.convolve(np.pad(lf,(k//2,k-k//2-1),'edge'),ker,'valid'))
    ph=2*np.pi*np.cumsum(f*(1+0.008*np.sin(2*np.pi*6.5*t)*np.minimum(1,t/0.3)))/sr; s=np.zeros_like(t)
    for kk in range(1,15):
        x=kk*base; w=(1/kk**0.5)*(0.25+np.exp(-((x-1300)/650)**2)+0.7*np.exp(-((x-2900)/800)**2)); s+=w*np.sin(kk*ph)
    e=np.minimum(1,t/0.03)*np.minimum(1,np.maximum(0,d-t)/0.12); pos=0
    for dg,du in notes:
        i0=int(pos*sr); L=len(e[i0:i0+int(0.03*sr)]); e[i0:i0+L]*=np.linspace(0.6,1,L); pos+=du
    return s*e*0.16*g
def cstab(freqs,d=0.3):
    return cache(('cs',tuple(round(x,1) for x in freqs),d),lambda: choirf(freqs)(d,0.02,min(0.14,d/2)))
def sstab(freqs,d=0.25,br=1.15):
    return cache(('ss',tuple(round(x,1) for x in freqs),d,br),lambda: stringsf(freqs,br)(d,0.012,min(0.14,d/2)))
def bstab(freqs,d=0.3):
    return cache(('bs',tuple(round(x,1) for x in freqs),d),lambda: brassf(freqs)(d,0.03,min(0.12,d/2)))
def crash(t0,g=1.0):
    t=tt(2.5); nz=np.diff(rng.standard_normal(len(t)+1)); addn(nz*np.exp(-t*2.2)*0.3,t0,0.5,g,0.8,0.6)
def steps(a,b,st):
    n=int(round((b-a)/st)); return [(i,a+i*st) for i in range(n)]
# A natural minor and A major material
C2,F2,G2,B2n,C3,D3,E3n,F3,G3,A3n,B3,C4,D4,E4n,G4,A4=65.41,87.31,98.0,123.47,130.81,146.83,164.81,174.61,196.0,220.0,246.94,261.63,293.66,329.63,392.0,440.0
MIN=[("Am",55.0,[110.0,164.81,220.0,261.63,329.63]),("F",43.65,[87.31,174.61,220.0,261.63,349.23]),("C",65.41,[130.81,196.0,261.63,329.63,392.0]),("G",49.0,[98.0,196.0,246.94,293.66,392.0])]
MAJP=[("A",55.0,[110.0,164.81,220.0,277.18,329.63]),("D",73.42,[146.83,220.0,293.66,369.99,440.0]),("E",82.41,[164.81,246.94,329.63,415.3,493.88]),("A",55.0,[110.0,164.81,220.0,277.18,329.63])]
def bar_of(M,t0,per=4): return int(((t0-M['A'])/M['b'])//per)
def finish(M,chord,drumfn=None,extra=None,quiet=False):
    """the stop, the title hit and the credit tail"""
    cur[0]=1; TT,TC=M['TT'],M['TC']
    if drumfn: drumfn(TT)
    if not quiet: subdrop(TT,1.2,2.6)
    sus(stringsf(chord,1.25),TT,TC+0.3,0.9,0.12,2.5)
    if extra: extra(TT,TC)
    sus(padf([chord[0]/2,chord[0],chord[1]]),TC,T-0.1,0.5,0.4,min(3.0,T-TC-0.5)); cur[0]=0

def st_symphonic(M):
    b=M['b']; A,B,K,C,Q,S=M['A'],M['B'],M['K'],M['C'],M['Q'],M['S']
    for i,t0 in steps(A,K,b/2)+steps(C,S,b/2):
        nm,root,ch=MIN[bar_of(M,t0)%4]; loud=0.55 if t0<B else 0.8 if t0<K else 1.0
        note=[ch[0],ch[0],ch[1],ch[0],ch[2],ch[0],ch[1],ch[0]][i%8]
        addn(sstab([note*2],0.2),t0,0.38,loud*(1.0 if i%2==0 else 0.75),0.9,0.4); addn(sstab([note],0.2,1.3),t0,0.62,loud*0.7,0.9,0.3)
        if t0>=C: addn(sstab([note*4],0.2),t0,0.5,0.5,0.9,0.5)
    for i,t0 in steps(A,K,b)+steps(C,S,b):
        nm,root,ch=MIN[bar_of(M,t0)%4]
        if i%2==0: addn(timp(root*2,0.9 if t0>=B else 0.6),t0,0.5,1,0.9,0.5)
        if t0>=B:
            for q,g in ((0,.9),(0.5,.5),(0.75,.5)): addn(snare(g*(0.8 if t0<C else 1.0)),t0+q*b,0.55,1,0.85,0.4)
    for a_,b_ in ((B,K),(C,S)):
        for i,t0 in steps(a_,b_,4*b):
            nm,root,ch=MIN[bar_of(M,t0)%4]; e=min(t0+4*b+0.1,b_)
            sus(brassf([root*2,ch[0],ch[1]]),t0,e,0.6 if a_==B else 0.9,0.15,0.15); sus(stringsf(ch,1.25),t0,e,0.5 if a_==B else 0.8,0.1,0.15)
    for i,t0 in steps(C,Q,2*b): addn(bstab([[329.63,440.0,523.25,493.88][i%4]],2*b*0.9),t0,0.45,0.9,0.9,0.6)       # horn motif
    sus(stringsf([110.0,164.81],1.4),K,C,0.5,0.2,0.2); addn(bstab([329.63],(C-K)*0.8),K,0.45,0.6,0.9,0.7)
    for i,t0 in steps(Q,S,b/4): addn(snare(0.5+0.5*i/max(1,(S-Q)/(b/4))),t0,0.55,1,0.85,0.4)
    for i,t0 in steps(Q,S,b/2): addn(timp(110.0,0.7+0.4*i/8),t0,0.5,1,0.9,0.5)
    for t0 in (A,B,C): crash(t0,.7)
    finish(M,[110.0,164.81,220.0,277.18,329.63],lambda t:(addn(timp(110.0,1.6),t,0.5,1,0.9,0.6),crash(t,1.0),taiko(1.5,t)),lambda TT,TC:sus(brassf([55.0,110.0,164.81,220.0,277.18]),TT,TC,0.9,0.06,3))

def st_wardrums(M):
    b=M['b']; A,B,K,C,Q,S=M['A'],M['B'],M['K'],M['C'],M['Q'],M['S']
    sus(stringsf([55.0,82.41],1.15),A,S,0.6,2,0.03); sus(brassf([55.0]),B,S,0.5,4,0.03)
    for i,t0 in steps(A,K,b/4)+steps(C,S,b/4):
        k=i%16; sec=0 if t0<B else 1 if t0<K else 2
        if k in (0,8): taiko(0.9+0.15*sec,t0)
        if k in (4,12): addn(dhol_lo(0.9),t0,0.4,1,0.9,0.4)
        if sec>=1 and k in (3,6,11,14): addn(dhol_lo(0.6),t0,0.6,1,0.9,0.3)
        acc=(k%16 in (0,3,6,8,11,14)) if sec==2 else (k%4==2)
        if sec>=1 or k%2==0: addn(dhol_hi(1.0 if acc else 0.45),t0,0.3+0.4*(k%2),1,0.9,0.3)
        if k%4==0: addn(na(0.8),t0,0.7,1,0.85,0.4)
    addn(heart(1.0),K,0.5,1,0.9,0.4); addn(heart(1.0),K+2*b,0.5,1,0.9,0.4)
    for i,t0 in steps(Q,S,b/4): g=0.6+0.6*i/max(1,(S-Q)/(b/4)); addn(bigdrum(g),t0,0.5,1,0.9,0.5); addn(dhol_hi(g),t0,0.5,1,0.9,0.3)
    finish(M,[55.0,110.0,164.81],lambda t:(taiko(2.0,t),addn(dhol_lo(1.5),t,0.5,1,0.9,0.5)),lambda TT,TC:[taiko(1.2,TT+k*M['b']*2) for k in (1,2)])

def st_tabla(M):
    b=M['b']; A,B,K,C,Q,S=M['A'],M['B'],M['K'],M['C'],M['Q'],M['S']
    tanp(A-1.0,S,0.5)
    MEL=["S","R","G","P","D","S'","D","P","G","P","D","S'","R'","S'","D","P"]
    for i,t0 in steps(A,K,b/4)+steps(C,S,b/4):
        k=i%8; sec=0 if t0<B else 1 if t0<K else 2
        m=MEL[(i//4)%16] if sec<2 else MEL[(i//2)%16]
        if k in (0,3,6): addn(sitar(220*deg(m),0.9+0.1*sec),t0,0.4,1,0.9,0.5)
        else: addn(sitar(440.0,0.5),t0,0.6,1,0.9,0.4)                     # chikari
        bol=["dha","ge","na","ti","na","ka","dhi","na"][k]; g=0.7+0.15*sec
        if bol in ("dha","dhi"): addn(tab_ge(g),t0,0.45,1,0.9,0.3); addn(tab_na(g,440.0,0.2 if bol=="dhi" else 0.12),t0,0.6,1,0.9,0.3)
        elif bol=="ge": addn(tab_ge(g*0.7),t0,0.45,1,0.9,0.3)
        elif bol=="ka": addn(tab_ka(g),t0,0.5,1,0.9,0.2)
        else: addn(tab_na(g*0.8,440.0,0.10),t0,0.6,1,0.9,0.3)
    for i,t0 in steps(K,C,b): addn(sitar(220*deg(["S","G","P","S'"][i%4]),0.9,2.2),t0,0.45,1,0.9,0.7)
    # tihai: a phrase three times, landing on the stop
    L=(S-Q)/3
    for r in range(3):
        for j,(bol,off) in enumerate((("dha",0),("ti",0.25),("dha",0.5),("ge",0.625),("na",0.75))):
            t0=Q+r*L+off*L; addn(tab_ge(1.1),t0,0.45,1,0.9,0.3) if bol in("dha","ge") else None; addn(tab_na(1.1,440.0,0.14),t0,0.6,1,0.9,0.3); addn(sitar(220*deg(["G","P","S'"][r]),1.0),t0,0.4,1,0.9,0.5)
    finish(M,[110.0,164.81,220.0,275.0,330.0],lambda t:(addn(tab_ge(1.6),t,0.5,1,0.9,0.4),addn(tab_na(1.4,440.0,0.3),t,0.5,1,0.9,0.4),[addn(sitar(f,1.0,2.4),t+0.03*j,0.4+0.05*j,1,0.9,0.7) for j,f in enumerate((110.0,165.0,220.0,275.0,330.0,440.0))]),lambda TT,TC:(ghanta(TT,.8),tanp(TT,T-0.5,0.5)),quiet=True)

def st_electro(M):
    b=M['b']; A,B,K,C,Q,S=M['A'],M['B'],M['K'],M['C'],M['Q'],M['S']
    for i,t0 in steps(A,K,b/2)+steps(C,S,b/2):
        nm,root,ch=MIN[bar_of(M,t0)%4]; sec=0 if t0<B else 1 if t0<K else 2
        addn(sbass(root,b/2*0.9,0.9,0.35+0.3*sec),t0,0.5,1,1.0,0.1)
        addn(hat(0.6 if i%2 else 0.3),t0,0.65,1,0.9,0.2)
    for i,t0 in steps(B,K,b)+steps(C,S,b):
        addn(kick(1.1),t0,0.5,1,1.0,0.15)
        if i%2==1: addn(clap(0.9),t0,0.5,1,0.9,0.4)
    for i,t0 in steps(B,K,b/4)+steps(C,S,b/4):
        nm,root,ch=MIN[bar_of(M,t0)%4]; addn(synth([ch[2],ch[3],ch[4],ch[3]*2][i%4]*(2 if t0>=C else 1),0.16,0.6),t0,0.3+0.4*((i%4)/3),1,0.8,0.6)
    for i,t0 in steps(C,S,b):
        nm,root,ch=MIN[bar_of(M,t0)%4]; addn(sstab(ch,b*0.45,1.0),t0+b/2,0.5,0.9,0.9,0.5)      # off-beat stabs
    sus(stringsf([110.0,164.81,220.0],1.0),K,C,0.6,0.3,0.2); sus(cosmicf,A,S,0.5,2,0.03)
    riser(C-M['b']*4,M['b']*4,.6)
    for i,t0 in steps(Q,S,b/4): addn(snare(0.5+0.6*i/max(1,(S-Q)/(b/4))),t0,0.5,1,0.9,0.4)
    riser(Q,S-Q,.8)
    finish(M,[110.0,164.81,220.0,261.63,329.63],lambda t:(addn(kick(1.6),t,0.5,1,1.0,0.3),addn(sbass(55.0,2.5,1.2,0.2),t,0.5,1,1.0,0.2)),None)

def st_choir(M):
    b=M['b']; A,B,K,C,Q,S=M['A'],M['B'],M['K'],M['C'],M['Q'],M['S']
    for i,t0 in steps(A,K,b/2)+steps(C,S,b/2):
        nm,root,ch=MIN[bar_of(M,t0)%4]; sec=0 if t0<B else 1 if t0<K else 2
        acc=1.0 if i%4 in (0,3) else 0.65
        addn(cstab(ch[1:4],b/2*0.8),t0,0.5,(0.6+0.2*sec)*acc,0.9,0.7)
        if sec==2: addn(cstab([ch[3]*2,ch[4]*2],b/2*0.8),t0,0.5,0.5*acc,0.9,0.7); addn(sstab([ch[0]*2],0.2),t0,0.4,0.7,0.9,0.4)
    for i,t0 in steps(A,K,b)+steps(C,S,b):
        nm,root,ch=MIN[bar_of(M,t0)%4]
        if i%4==0: addn(bstab([root*2,ch[0]],b*3.6),t0,0.5,0.8 if t0>=B else 0.5,0.9,0.6)
        if i%2==0: taiko(0.8 if t0<B else 1.1,t0)
        elif t0>=B: addn(bigdrum(0.7),t0,0.5,1,0.9,0.5)
    for t0 in (A,B,C): ghanta(t0,.9)
    sus(choirf([220.0,329.63]),K,C,0.5,0.4,0.3)
    for i,t0 in steps(Q,S,b/2): addn(cstab([f*2**(i/12) for f in (220.0,277.18,329.63)],b/2*0.8),t0,0.5,0.7+0.05*i,0.9,0.7); taiko(1.0+0.05*i,t0)
    finish(M,[110.0,164.81,220.0,277.18,329.63],lambda t:(taiko(1.9,t),ghanta(t,1.0)),lambda TT,TC:(sus(choirf([110.0,220.0,277.18,329.63,440.0]),TT,TC+0.3,1.0,0.1,2.5),sus(brassf([55.0,110.0,164.81]),TT,TC,0.8,0.06,3)))

def st_piano(M):
    b=M['b']; A,B,K,C,Q,S=M['A'],M['B'],M['K'],M['C'],M['Q'],M['S']
    for i,t0 in steps(A,K,b/4)+steps(C,S,b/4):
        nm,root,ch=MIN[bar_of(M,t0)%4]; sec=0 if t0<B else 1 if t0<K else 2
        idx=[0,2,3,4,3,2,4,2][i%8]; addn(piano(ch[idx]*2,0.75 if i%4 else 1.0),t0,0.35+0.3*(idx/4),1,0.9,0.5)
        if i%8==0: addn(piano(root*2,1.0,2.4),t0,0.45,1,0.9,0.5)
    for i,t0 in steps(B,K,b)+steps(C,S,b):
        nm,root,ch=MIN[bar_of(M,t0)%4]; addn(pizz(ch[0] if i%2==0 else ch[1],0.9),t0,0.55,1,0.9,0.4)
        if i%2==0: addn(kick(0.6 if t0<C else 0.9),t0,0.5,1,1.0,0.15)
    for i,t0 in steps(C,S,4*b):
        nm,root,ch=MIN[bar_of(M,t0)%4]; sus(stringsf(ch,1.3),t0,min(t0+4*b+0.1,S),0.75,0.15,0.15)
    for i,t0 in steps(C,S,b/2):
        nm,root,ch=MIN[bar_of(M,t0)%4]; addn(sstab([ch[2]*2],0.2),t0,0.6,0.6,0.9,0.4)
    for i,t0 in steps(K,C,b): addn(piano([329.63,261.63,220.0,329.63][i%4]*2,1.0,2.6),t0,0.5,1,0.9,0.7)
    n=int((S-Q)/(b/4))
    for i,t0 in steps(Q,S,b/4): addn(piano(220.0*2**([0,2,3,5,7,8,10,12,14,15,17,19,20,22,24,26][i%16]/12),0.9),t0,0.3+0.4*i/max(1,n),1,0.9,0.5)
    finish(M,[110.0,164.81,220.0,277.18,329.63],lambda t:[addn(piano(f,1.2,3.5),t,0.4+0.03*j,1,0.9,0.7) for j,f in enumerate((55.0,110.0,164.81,220.0,277.18,329.63,440.0))],None,quiet=True)

def st_temple(M):
    b=M['b']; A,B,K,C,Q,S=M['A'],M['B'],M['K'],M['C'],M['Q'],M['S']
    sus(lambda d,a,r: reed([("S",d)],220.0,0.35)[:int(d*sr)],A,S,1.0,0.5,0.1); sus(lambda d,a,r: reed([("P",d)],220.0,0.25)[:int(d*sr)],A,S,1.0,0.5,0.1)
    PHR=["S:%g R:%g G:%g P:%g","P:%g D:%g S':%g D:%g","G:%g P:%g D:%g P:%g","S':%g R':%g S':%g D:%g","P:%g G:%g R:%g S:%g","G':%g R':%g S':%g D:%g"]
    for i,t0 in steps(A,K,4*b)+steps(C,S,4*b):
        sec=0 if t0<B else 1 if t0<K else 2
        if sec<2: p=PHR[i%5]%((b,)*4) ; addn(reed(P(p),440.0,0.9),t0,0.5,1,0.9,0.6)
        else:
            p=" ".join(x for x in [PHR[(i+3)%6]%((b/2,)*4),PHR[(i+1)%6]%((b/2,)*4)]); addn(reed(P(p),440.0,1.0),t0,0.5,1,0.9,0.6)
    for i,t0 in steps(A,K,b/4)+steps(C,S,b/4):
        k=i%16; sec=0 if t0<B else 1 if t0<K else 2
        if k in (0,6,10): addn(dhol_lo(0.9+0.1*sec),t0,0.45,1,0.9,0.3)
        if k in (4,12) or (sec>=1 and k in (3,7,14,15)) or (sec==2 and k%2==1): addn(dhol_hi(0.9 if k in (4,12) else 0.6),t0,0.6,1,0.9,0.3)
        if k%4==0: addn(bell(SA*16,0.5,0.4,6),t0,0.5,1,0.9,0.4)          # talam
    addn(reed(P("S':%g"%(C-K)),440.0,0.9),K,0.5,1,0.9,0.7)
    for i,t0 in steps(Q,S,b/4): g=0.6+0.6*i/max(1,(S-Q)/(b/4)); addn(dhol_hi(g),t0,0.6,1,0.9,0.3); addn(dhol_lo(g*0.7),t0,0.45,1,0.9,0.3) if i%2==0 else None
    finish(M,[110.0,164.81,220.0,275.0,330.0],lambda t:(addn(dhol_lo(1.6),t,0.5,1,0.9,0.4),conch(t,3.5,.7),ghanta(t,.9)),lambda TT,TC:addn(reed(P("S:%g"%min(3.0,TC-TT)),440.0,0.8),TT,0.5,1,0.9,0.7),quiet=True)

def st_fanfare(M):
    b=M['b']; A,B,K,C,Q,S=M['A'],M['B'],M['K'],M['C'],M['Q'],M['S']
    for i,t0 in steps(A,K,4*b)+steps(C,S,4*b):
        nm,root,ch=MAJP[bar_of(M,t0)%4]; sec=0 if t0<B else 1 if t0<K else 2; top=[ch[2],ch[3],ch[4]]
        for off,du,nt in ((0,0.5,0),(0.5,0.25,0),(0.75,0.25,1),(1,1,2),(2,0.5,1),(2.5,0.5,2),(3,1,2 if sec<2 else 2)):
            fr=[top[nt]] if sec==0 else [top[nt],top[max(0,nt-1)]] if sec==1 else [top[nt],top[max(0,nt-1)],top[nt]*2]
            addn(bstab(fr,du*b*0.9),t0+off*b,0.45,0.8+0.1*sec,0.9,0.6)
        sus(brassf([root*2,ch[0]]),t0,min(t0+4*b+0.05,K if t0<K else S),0.5+0.15*sec,0.08,0.12)
        if sec==2: sus(stringsf(ch,1.25),t0,min(t0+4*b+0.05,S),0.8,0.1,0.12)
        crash(t0,.5) if i%2==0 else None
    for i,t0 in steps(A,K,b)+steps(C,S,b):
        nm,root,ch=MAJP[bar_of(M,t0)%4]
        if i%2==0: addn(timp(root*2,0.8 if t0<B else 1.0),t0,0.5,1,0.9,0.5)
        if t0>=B:
            for q,g in ((0,.9),(0.25,.4),(0.5,.6),(0.75,.4)): addn(snare(g),t0+q*b,0.55,1,0.85,0.4)
        if t0>=C: addn(sstab([ch[0]*2],0.2),t0,0.4,0.7,0.9,0.4); addn(sstab([ch[1]*2],0.2),t0+b/2,0.4,0.6,0.9,0.4)
    addn(bstab([329.63],(C-K)*0.85),K,0.45,0.7,0.9,0.7); sus(stringsf([110.0,164.81,220.0],1.4),K,C,0.5,0.3,0.2)
    for i,t0 in steps(Q,S,b/4): addn(snare(0.5+0.6*i/max(1,(S-Q)/(b/4))),t0,0.55,1,0.85,0.4); addn(timp(110.0,0.6+0.5*i/8),t0,0.5,1,0.9,0.5) if i%2==0 else None
    addn(bstab([220.0,277.18,329.63,440.0],(S-Q)),Q,0.45,0.9,0.9,0.6)
    finish(M,[110.0,164.81,220.0,277.18,329.63],lambda t:(addn(timp(110.0,1.7),t,0.5,1,0.9,0.6),crash(t,1.0)),lambda TT,TC:sus(brassf([55.0,110.0,164.81,220.0,277.18,329.63]),TT,TC,1.0,0.05,3))

def st_clock(M):
    b=M['b']; A,B,K,C,Q,S=M['A'],M['B'],M['K'],M['C'],M['Q'],M['S']
    for i,t0 in steps(A-2*b,S,b/2): addn(tick(0.9,i%2==0),t0,0.35 if i%2==0 else 0.65,1,1.0,0.25)
    for i,t0 in steps(A,K,b/2)+steps(C,S,b/2):
        nm,root,ch=MIN[bar_of(M,t0)%4]; sec=0 if t0<B else 1 if t0<K else 2
        note=[ch[0],ch[0],ch[1],ch[0],ch[0],ch[0],ch[2],ch[0]][i%8]; addn(sstab([note],0.2,1.3),t0,0.55,0.8+0.1*sec,0.9,0.3); addn(sstab([note/2],0.22,1.4),t0,0.45,0.6,0.9,0.3)
        if i%8 in (3,7): addn(pizz(ch[3],0.9),t0,0.7,1,0.9,0.4)
    for i,t0 in steps(B,K,b/4)+steps(C,S,b/4):
        nm,root,ch=MIN[bar_of(M,t0)%4]; addn(sstab([[ch[2],ch[3],ch[4],ch[3]][i%4]*2],0.14),t0,0.4,0.5 if t0<C else 0.7,0.9,0.4)
    for i,t0 in steps(A,K,4*b)+steps(C,S,4*b): subdrop(t0,0.6 if t0<B else 0.9,1.2); addn(kick(0.9),t0,0.5,1,1.0,0.2)
    sus(brassf([55.0,58.27]),C,S,0.9,(S-C)*0.9,0.03)
    for i,t0 in steps(C,S,b): addn(bell(SA*12,0.5,0.6,5),t0,0.6,1,0.9,0.5)
    for i,t0 in steps(Q,S,b/4): addn(tick(1.0,i%2==0),t0,0.5,1,1.0,0.25)
    riser(Q,S-Q,.7)
    finish(M,[110.0,164.81,220.0,261.63,329.63],lambda t:(addn(kick(1.6),t,0.5,1,1.0,0.3),taiko(1.4,t)),lambda TT,TC:[addn(tick(0.8,k%2==0),TT+1.0+k*0.5,0.5,1,1.0,0.3) for k in range(int((TC-TT-1.0)/0.5))])

def st_break(M):
    b=M['b']; A,B,K,C,Q,S=M['A'],M['B'],M['K'],M['C'],M['Q'],M['S']
    for i,t0 in steps(A,K,b/4)+steps(C,S,b/4):
        k=i%16; sec=0 if t0<B else 1 if t0<K else 2
        if k in (0,10) or (sec==2 and k==7): addn(kick(1.1),t0,0.5,1,1.0,0.15)
        if k in (4,12): addn(snare(1.0),t0,0.5,1,0.9,0.4)
        if sec>=1 and k in (7,9,15): addn(snare(0.4),t0,0.55,1,0.9,0.3)
        if k%2==0: addn(hat(0.6),t0,0.65,1,0.9,0.2)
        elif sec>=1: addn(hat(0.3),t0,0.35,1,0.9,0.2)
    for i,t0 in steps(A,K,4*b)+steps(C,S,4*b):
        nm,root,ch=MIN[bar_of(M,t0)%4]; e=min(t0+4*b,K if t0<K else S)
        addn(sbass(root,e-t0,1.0,0.25),t0,0.5,1,1.0,0.1)
        if t0>=C: sus(choirf(ch[1:4]),t0,e+0.05,0.7,0.1,0.12); sus(stringsf(ch,1.2),t0,e+0.05,0.7,0.08,0.12)
    for i,t0 in steps(A,K,b)+steps(C,S,b):
        nm,root,ch=MIN[bar_of(M,t0)%4]; addn(sstab(ch[1:],b*0.4,1.1),t0+b/2,0.5,0.7 if t0<C else 0.95,0.9,0.5)
    for i,t0 in steps(B,K,b/4)+steps(C,S,b/4):
        nm,root,ch=MIN[bar_of(M,t0)%4]; addn(synth([ch[4],ch[3],ch[2],ch[3]][i%4]*2,0.12,0.45),t0,0.3+0.4*((i%4)/3),1,0.8,0.6)
    sus(stringsf([110.0,164.81,220.0],1.3),K,C,0.5,0.3,0.2)
    for i,t0 in steps(Q,S,b/4): addn(snare(0.5+0.6*i/max(1,(S-Q)/(b/4))),t0,0.5,1,0.9,0.4)
    riser(Q,S-Q,.8)
    finish(M,[110.0,164.81,220.0,261.63,329.63],lambda t:(addn(kick(1.7),t,0.5,1,1.0,0.3),addn(sbass(55.0,3.0,1.2,0.15),t,0.5,1,1.0,0.2),crash(t,.8)),lambda TT,TC:sus(choirf([110.0,220.0,261.63,329.63]),TT,TC+0.3,0.7,0.2,2.5))
STYLES=dict(symphonic=st_symphonic,wardrums=st_wardrums,tabla=st_tabla,electro=st_electro,choir=st_choir,piano=st_piano,temple=st_temple,fanfare=st_fanfare,clock=st_clock,brk=st_break)


def mixdown(bg_path,out_path,stop,ref,target=-13.5,keep_audio=0.3,boost_b=1.3):
    """reverb, gate the main bus at the stop, add the film's own sound underneath, write a WAV"""
    L=int(2.6*sr); ir=rng.standard_normal((L,2))*np.exp(-np.arange(L)/sr*2.6)[:,None]; ir[:int(0.012*sr)]=0
    def rms(x): return float(np.sqrt(np.mean(np.square(x,dtype=np.float64))))
    db=lambda x:20*np.log10(rms(x)+1e-9)
    nf=1<<int(np.ceil(np.log2(N+L))); outs=[]
    for dry,snd in BUS: outs.append((dry,np.stack([np.fft.irfft(np.fft.rfft(snd[:,c],nf)*np.fft.rfft(ir[:,c],nf))[:N] for c in (0,1)],1).astype(f32)))
    wg=rms(outs[0][0])/max(rms(outs[0][1]),1e-9)*0.45
    A=outs[0][0]+outs[0][1]*wg; Bm=outs[1][0]+outs[1][1]*wg; tm=np.arange(N)/sr
    A*=np.interp(tm,[0,stop-0.012,stop,T],[1,1,0,0]).astype(f32)[:,None]
    mus=(A+boost_b*Bm)*np.interp(tm,[0,T-1.5,T-0.05],[1,1,0]).astype(f32)[:,None]
    a_,b_=int(ref[0]*sr),int(ref[1]*sr); mus*=f32(10**((target-db(mus[a_:b_]))/20)); mus=np.tanh(mus*1.5)/1.5
    mix=mus
    if bg_path and keep_audio>0:
        w=wave.open(bg_path); bg=(np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).reshape(-1,w.getnchannels())/32768).astype(f32)
        if bg.shape[1]==1: bg=np.repeat(bg,2,1)
        bg=np.pad(bg[:N,:2],((0,max(0,N-len(bg))),(0,0))); bg[int(stop*sr):]=0
        if rms(bg)>1e-5: bg*=f32(10**((target-9+20*np.log10(max(keep_audio,1e-3)/0.3)-db(bg[a_:b_] if rms(bg[a_:b_])>1e-5 else bg))/20)); mix=mus+bg
    mix=np.tanh(mix*1.1)/1.1
    ww=wave.open(out_path,'wb'); ww.setnchannels(2); ww.setsampwidth(2); ww.setframerate(sr); ww.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); ww.close()
