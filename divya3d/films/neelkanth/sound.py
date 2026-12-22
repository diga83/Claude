"""Original score and effects, synthesised here (no samples, so no licences). python sound.py -> data/mix.wav
Beats follow data/lines.json. Raga colour: Bhairav (Sa re Ga ma Pa dha Ni), Sa = C#."""
import json, numpy as np; from scipy.io import wavfile; from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
import os; os.chdir(os.path.dirname(os.path.abspath(__file__))); SR = 48000; L = json.load(open('data/lines.json')); D = L['duration'] + 1.2; N = int(D*SR); T = np.arange(N)/SR; rng = np.random.default_rng(4); st = [l['start'] for l in L['lines']]; en = [l['end'] for l in L['lines']]
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x); lp = lambda x, f: sosfilt(butter(3, f, 'low', fs=SR, output='sos'), x); hp = lambda x, f: sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
SA = 69.30; sc = lambda d, o=0: SA*2**(o + [0, 1, 4, 5, 7, 8, 11][d % 7]/12 + d//7)
bus = {k: np.zeros((N, 2)) for k in ('music', 'fx')}
def put(b, x, t, g=1., pan=0.):
    i = int(t*SR); 
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N-i)]; bus[b][i:i+len(x), 0] += x*g*np.sqrt((1-pan)/2)*1.41; bus[b][i:i+len(x), 1] += x*g*np.sqrt((1+pan)/2)*1.41
env = lambda pts: np.interp(T, *zip(*pts)); tt = lambda d: np.arange(int(d*SR))/SR
def pluck(f, d=5., bright=.5):                       # tanpura string: buzzing harmonics that bloom
    t = tt(d); x = sum(np.sin(2*np.pi*f*k*t*(1+.00002*k*k) + rng.uniform(0, 6))*np.exp(-t*(.5+.10*k))*(1/k**.8)*(1 + 1.2*np.exp(-((t-.12*k**.5)/.35)**2)) for k in range(1, 26)); return lp(x, 900+4200*bright)*(1-np.exp(-t*300))*.12
def bell(f, d=6.): t = tt(d); return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r, a, k in ((.5, .35, .5), (1, 1, .7), (1.003, .6, .75), (2.01, .5, 1.3), (2.74, .45, 1.9), (3.76, .3, 2.7), (5.2, .2, 4), (6.8, .12, 6)))*.2*(1-np.exp(-t*900))
def drum(f=62, d=1.4, hit=.5): t = tt(d); return (np.sin(2*np.pi*(f*t + f*.9*.045*(1-np.exp(-t/.045))))*np.exp(-t*4.2) + hit*bp(rng.normal(size=len(t)), 180, 1800)*np.exp(-t*38))*.9
def dhol(f=190): t = tt(.32); return (np.sin(2*np.pi*(f*t+3*np.exp(-t*30)))*np.exp(-t*17) + .5*np.sin(2*np.pi*f*1.51*t)*np.exp(-t*22) + .3*hp(rng.normal(size=len(t)), 2500)*np.exp(-t*90))*.5
def conch(d=3.4, f=185): t = tt(d); e = np.minimum(t/.7, 1)*np.minimum((d-t)/.8, 1); v = f*(1 - .10*np.exp(-t*3.5) + .004*np.sin(2*np.pi*5*t)*np.minimum(t/1.5, 1)); ph = 2*np.pi*np.cumsum(v)/SR; x = sum(np.sin(k*ph)*a for k, a in ((1, 1), (2, .75), (3, .5), (4, .28), (5, .15), (6, .08))); return (x + .12*bp(rng.normal(size=len(t)), 300, 1400))*np.clip(e, 0, 1)*.2
def flute(notes):                                    # bansuri with meend (slides) and breath
    d = sum(n[1] for n in notes); t = tt(d+.6); ks = np.r_[0, np.cumsum([n[1] for n in notes])]; f = np.interp(t, np.concatenate([[k+.10, k+n[1]-.02] for k, n in zip(ks, notes)]), np.log2(np.concatenate([[n[0]]*2 for n in notes]))); vib = .006*np.sin(2*np.pi*5.2*t)*np.clip((t % 1.2)/.6, 0, 1)
    ph = 2*np.pi*np.cumsum(2**(f+vib))/SR; e = np.clip(t/.25, 0, 1)*np.clip((d+.5-t)/.6, 0, 1); return (np.sin(ph) + .28*np.sin(2*ph) + .09*np.sin(3*ph) + .05*bp(rng.normal(size=len(t)), 1500, 6000))*e*.16
def choir(freqs, d, a=1.5):                          # "aah" pad: detuned saws through vowel formants
    t = tt(d); x = 0
    for f in freqs:
        for _ in range(5): df = f*(1+rng.normal()*.0035); x = x + sum(np.sin(2*np.pi*df*k*t + rng.uniform(0, 6) + .25*np.sin(2*np.pi*rng.uniform(4.5, 5.6)*t))/k for k in range(1, 15))
    x = bp(x, 520, 820)*1.0 + bp(x, 1000, 1300)*.55 + bp(x, 2400, 3000)*.2 + lp(x, 300)*.35; return x*np.clip(t/a, 0, 1)*np.clip((d-t)/a, 0, 1)*.028
def swell(d, lo, hi, up=True): t = tt(d); x = bp(rng.normal(size=len(t)), lo, hi); e = (t/d)**3 if up else np.exp(-t*3.2/d*1.5); return x*e
# ---- score
t = 0.; i = 0
while t < D-2: put('music', pluck(sc([4, 7, 7, 0][i % 4], 1 if i % 4 != 3 else 1), bright=.35), t, .50, [-.4, .3, -.2, .2][i % 4]); t += .82; i += 1
dr = (np.sin(2*np.pi*SA*T) + .5*np.sin(2*np.pi*SA*1.5*T) + .4*np.sin(2*np.pi*SA*2*T + np.sin(T*.7)))*(1+.15*np.sin(2*np.pi*.13*T))*.10; put('music', dr, 0, .8)
put('music', choir([sc(0, 1), sc(4, 1), sc(7, 1)], 6.2), 0, .8)
put('music', choir([sc(0, 1), sc(2, 1), sc(4, 1)], 8.4), st[1]-.6, .9)
b0 = st[1]-.05; beat = .46                             # churning rhythm
for k in range(int((st[3]-b0)/beat)):
    if k % 2 == 0: put('music', drum(58, hit=.4), b0+k*beat, .42)
    put('music', dhol(180 if k % 4 else 150), b0+k*beat, .30, .2); 
    if k % 4 in (1, 3): put('music', dhol(240), b0+(k+.5)*beat, .22, -.25)
put('music', choir([sc(0, 1), sc(1, 1), sc(5, 0)], en[3]-st[3]+1.0, .8), st[3]-.2, 1.25)   # flat second: dread
for k, q in enumerate(np.linspace(st[3]+.1, en[4]-1.2, 9)): put('music', drum(46, 1.8, .25), q, .55)
put('music', choir([sc(0, 1), sc(4, 1), sc(7, 1), sc(9, 1)], 3.8, .5), en[4]-1.35, 1.3)
put('music', flute([(sc(4, 2), .8), (sc(5, 2), .5), (sc(4, 2), .7), (sc(2, 2), .8), (sc(1, 2), .6), (sc(0, 2), 1.6)]), st[6]-.35, .55, .1)
put('music', choir([sc(0, 1), sc(4, 1), sc(9, 1)], 8.2, 1.6), st[7]-.2, 1.25); put('music', choir([sc(0, 1), sc(2, 1), sc(4, 1), sc(7, 2)], D-st[9]+.2, 1.8), st[9]-1., 1.0)
put('music', flute([(sc(0, 2), .7), (sc(2, 2), .7), (sc(4, 2), 1.3), (sc(3, 2), .5), (sc(2, 2), .9), (sc(1, 2), .5), (sc(0, 2), 2.2)]), st[9]-.3, .42, -.1)
# ---- effects
put('fx', drum(38, 3., .6), .05, 1.1); put('fx', bell(277), .1, .8); put('fx', swell(1.2, 200, 2500), st[1]-1.25, .22)
sea = lp(rng.normal(size=N), 700)*(1+.5*np.sin(2*np.pi*T/4.1))*env([(0, 0), (st[1]-.5, 0), (st[1], 1), (en[3], 1.1), (en[3]+.6, 0), (D, 0)]); put('fx', sea, 0, .16)
put('fx', conch(3.2), st[1]-.25, .55, -.2); put('fx', conch(2.6, 208), st[2]-.1, .3, .4)
for q in np.arange(st[1], st[3]-.3, .92): x = tt(.8); put('fx', bp(np.sign(np.sin(2*np.pi*(38+6*np.sin(x*4))*x))+rng.normal(size=len(x))*.4, 90, 520)*np.sin(np.pi*x/.8)**2, q, .16, .3*(-1)**int(q))   # rope strain
rise = st[3]+1.15; put('fx', swell(1.3, 60, 900), rise-1.25, .8); put('fx', drum(34, 4., .9), rise+.02, 1.4); put('fx', swell(3., 60, 1500, False), rise, .55)
x = tt(en[4]-rise); hiss = bp(rng.normal(size=len(x)), 2500, 7000)*(.5+.5*np.sin(2*np.pi*2.3*x+3*np.sin(x*3)))*np.clip(x, 0, 1); put('fx', hiss, rise, .045); put('fx', lp(rng.normal(size=len(x)), 90)*np.clip((x[-1]-x)/.7, 0, 1), rise, 1.0)
step = en[4]-1.30; put('fx', drum(48, 2.4, .8), step, 1.1); put('fx', bell(208), step, .6)
gulp = en[5]-.05                                     # the drink: a swallow, then silence and one heartbeat
g1 = tt(.22); put('fx', np.sin(2*np.pi*(190*g1-260*g1**2))*np.sin(np.pi*g1/.22)**2, gulp, .5); put('fx', swell(1.4, 300, 4000), gulp-1.45, .22); put('fx', drum(30, 3.4, .15), gulp+.24, 1.5)
for q in (gulp+.62, st[6]+1.0, st[6]+2.0, st[7]-.2): put('fx', drum(44, .5, .05), q, .6); put('fx', drum(40, .5, .05), q+.24, .42)
for k in range(5): put('fx', bell(2100+rng.uniform(0, 1500), .8), st[6]+.15+k*.07, .05, .4)                                   # her bangles
bl = st[7]+.95; put('fx', swell(1.0, 800, 9000), bl-1., .16); put('fx', bell(554, 5), bl, .4); put('fx', bell(831, 5), bl+.06, .25)
for k in range(26): put('fx', bell(sc([0, 2, 4, 6][k % 4], 5+k//13), 1.2), bl+k*.055, .035, rng.uniform(-.7, .7))
put('fx', drum(38, 3., .6), st[8]+1.35, 1.1); put('fx', bell(277), st[8]+1.35, .8); wind = bp(rng.normal(size=N), 250, 900)*(1+.6*np.sin(2*np.pi*T/5.3))*env([(0, .6), (st[1]-.4, .3), (st[1], 0), (st[4], 0), (st[5], .6), (D, .8)]); put('fx', wind, 0, .035)
put('fx', bell(208, 7), en[9]+.25, .75)
# ---- mix: hall reverb, duck under the voice, limit
ir = np.stack([rng.normal(size=int(2.8*SR))*np.exp(-tt(2.8)*2.6) for _ in range(2)], 1); ir[:int(.012*SR)] = 0; ir /= np.sqrt((ir**2).sum(0))
rev = lambda x, a: x + a*np.stack([lp(hp(fftconvolve(x[:, c], ir[:, c])[:N], 160), 6000) for c in range(2)], 1)
sr, v = wavfile.read('data/narration.wav'); v = resample_poly(v/32768., 2, 1); v = np.r_[v, np.zeros(max(0, N-len(v)))][:N]; v = hp(v, 65); v = v + .18*lp(v, 180); lvl = np.sqrt(np.convolve(v**2, np.ones(4800)/4800, 'same')); v = v*np.interp(lvl, [0, .02, .08, .2], [1, 1.5, 1.15, .8]); v /= abs(v).max()
duck = 1 - .56*np.clip(np.convolve(lvl > .012, np.ones(9600)/9600, 'same')*1.3, 0, 1)
nm = lambda x, r: x*r/np.sqrt((x**2).mean()); m = nm(rev(bus['music'], .5), .085)*duck[:, None]; f = nm(rev(bus['fx'], .35), .060)*(.45+.55*duck)[:, None]; vv = np.stack([v, v], 1)*.80; vv = vv + .10*np.stack([fftconvolve(v, ir[:, c])[:N] for c in range(2)], 1)
y = vv + m + f; y *= np.minimum(1, (D-T)/1.0)[:, None]; y = np.tanh(y*1.15)/np.tanh(1.15); y *= .89/abs(y).max(); wavfile.write('data/mix.wav', SR, (y*32767).astype(np.int16))
json.dump(dict(rise=rise, step=step, gulp=gulp, blue=bl, name=st[8]+1.35, duration=D), open('data/beats.json', 'w'), indent=1); r = lambda x: round(20*np.log10(np.sqrt((x[int(st[1]*SR):int(en[3]*SR)]**2).mean())), 1); print('dur', D, 'dB voice/music/fx', r(vv), r(m), r(f))
