"""Neelkanth compositor. python comp.py <plates> <out.mp4>  |  python comp.py <plates> sheet out.jpg t1,t2,..."""
import sys, os, json, math, subprocess, numpy as np, cv2; from multiprocessing import Pool; from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1); HERE = os.path.dirname(os.path.abspath(__file__)); PL = os.path.abspath(sys.argv[1]); W, H, FPS = 1080, 1920, 24; FT = HERE+'/../../fonts/'
LN = json.load(open(HERE+'/data/lines.json'))['lines']; WD = json.load(open(HERE+'/data/words.json')); B = json.load(open(HERE+'/data/beats.json')); D = B['duration']; st = [l['start'] for l in LN]; en = [l['end'] for l in LN]
S = lambda x, a, b: (lambda u: u*u*(3-2*u))(np.clip((x-a)/(b-a), 0, 1)); YY, XX = np.mgrid[0:H, 0:W].astype(np.float32); _c = {}
def cache(f):
    def g(*a):
        k = (f.__name__,)+a
        if k not in _c: _c[k] = f(*a)
        return _c[k]
    return g
@cache
def plate(n):                                           # premultiplied float RGBA (BGR order)
    p = cv2.imread(f'{PL}/{n}.png', cv2.IMREAD_UNCHANGED); p = cv2.resize(p, (W, H), interpolation=cv2.INTER_LANCZOS4 if p.shape[1] < W else cv2.INTER_AREA).astype(np.float32)/(65535. if p.dtype == np.uint16 else 255.)
    if p.shape[2] == 3: p = np.dstack([p, np.ones((H, W), np.float32)])
    p[..., :3] *= p[..., 3:]; return p
@cache
def tex(seed):                                          # tileable fractal noise, 0..1
    r = np.random.default_rng(seed); n = 1024; f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None])*n; f[0, 0] = 1; a = np.fft.irfft2(np.fft.rfft2(r.normal(size=(n, n)))*np.where(f < 2.5, 0, f**-1.75)); lo, hi = np.percentile(a, [1, 99]); return np.clip((a-lo)/(hi-lo), 0, 1).astype(np.float32)
samp = lambda T, x, y: cv2.remap(T, (x % 1024).astype(np.float32), (y % 1024).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
def view(img, z, cx=.5, cy=.42, dx=0., dy=0., rot=0.):  # zoom about a point, then pan
    M = cv2.getRotationMatrix2D((cx*W, cy*H), rot, z); M[0, 2] += dx; M[1, 2] += dy; return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC if z > 1.02 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
over = lambda bg, fg: bg*(1-fg[..., 3:]) + fg[..., :3]
screen = lambda a, b: 1-(1-np.clip(a, 0, 1))*(1-np.clip(b, 0, 1))
@cache
def hairmask(n):
    p = plate(n); l = p[..., :3].max(2)/np.maximum(p[..., 3], .05); m = ((l < .22) & (p[..., 3] > .5) & (YY > H*.40)).astype(np.float32); return cv2.GaussianBlur(m, (0, 0), 14)*S(YY, H*.42, H*.85)
def alive(n, t, chest=.62, amp=1.):                      # breath lifts the chest; loose hair drifts
    b = math.sin(2*math.pi*t/3.9); dy = amp*(-4.2*b)*S(YY, H*(chest-.14), H*(chest+.12)); dx = amp*(XX-W/2)/W*(-7*b)*S(YY, H*(chest-.1), H*(chest+.1)); h = hairmask(n)
    sw = amp*h*(6*np.sin(2*np.pi*(t*.31 - YY/900)) + 3*np.sin(2*np.pi*(t*.57 + XX/500 - YY/420))); return cv2.remap(plate(n), XX - dx - sw, YY - dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
@cache
def aura_img():
    n = 1500; im = np.zeros((n, n), np.uint8); c = n/2; R = n/2/1.42; u = np.linspace(-1, 1, 61); a = np.linspace(0, 2*np.pi, 1441)
    def add(r, th, w): p = np.stack([c+R*r*np.cos(th), c+R*r*np.sin(th)], 1); cv2.polylines(im, [np.round(p*16).astype(np.int32)], False, 255, w, cv2.LINE_AA, 4)
    for r, w in ((.70, 3), (.72, 1), (.86, 2), (.98, 4), (1., 1)): add(r*np.ones_like(a), a, w)
    for s in (1, -1): add(.79+s*.055*np.cos(a*24), a, 2); add(.92+s*.045*np.sin(a*36), a, 1)
    for i in range(32):
        ca = i*2*np.pi/32; big = i % 2 == 0; h = .24 if big else .13; wd = np.pi/32*(1.05 if big else .7)
        for k, w in ((1., 2), (.62, 1)): add(1.01+h*k*(1-np.abs(u)**1.6), ca+wd*k*np.sign(u)*(1-(1-np.abs(u))**1.7)*np.cos(u*1.2), w)
        s = np.linspace(0, 1, 10); add(1.03+(h+.10)*s, np.full(10, ca), 1)
    f = im.astype(np.float32)/255; return np.clip(f*.85 + cv2.GaussianBlur(f, (0, 0), 5)*.7 + cv2.GaussianBlur(f, (0, 0), 24)*.5, 0, 1)
def aura(img, t, cx, cy, R, power, col=(1., .66, .42)):
    A = aura_img(); M = cv2.getRotationMatrix2D((750, 750), t*5., R*1.42/750); M[0, 2] += cx-750; M[1, 2] += cy-750; a = cv2.warpAffine(A, M, (W, H), flags=cv2.INTER_AREA); return screen(img, a[..., None]*np.array(col, np.float32)*power)
def mist(img, t, y0, k, col=(.55, .42, .30), sp=22):
    d = samp(tex(3), XX*.55+t*sp, YY*1.1)*samp(tex(5), XX*.33-t*sp*.6, YY*.8+t*5); d = np.clip(d*2.1-.28, 0, 1)*S(YY, y0-180, y0+260)*k; return img*(1-d[..., None]) + d[..., None]*np.array(col, np.float32)
def snow(img, t, n=130, k=1., seed=1, col=(1., .93, .85)):
    r = np.random.default_rng(seed); L = np.zeros((H//2, W//2), np.float32); q = r.uniform(size=(n, 5))
    for a, b, z, ph, f in q:
        v = 30+130*z**2; y = (b*(H+100) + v*t) % (H+100)-50; x = (a*(W+100) + 22*math.sin(t*(.5+f)+ph*6) - 26*t*z) % (W+100)-50; rad = 1.2+2.2*z + (9*(z-.9)/.1 if z > .9 else 0); cv2.circle(L, (int(x*8), int(y*8)), int(rad*8), float(.75 if z < .9 else .13), -1, cv2.LINE_AA, 4)
    return screen(img, cv2.resize(cv2.GaussianBlur(L, (0, 0), 1.1), (W, H))[..., None]*np.array(col, np.float32)*k)
def flow(img, mask, vx, vy, t, per=2.6):                 # keep still water and cloud moving: two crossfaded advections
    out = 0
    for o in (0, .5): p = (t/per+o) % 1; w = 1-abs(2*p-1); s = (p-.5)*per; out = out + w*cv2.remap(img, XX-vx*s*mask, YY-vy*s*mask, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out
@cache
def masks(n):
    m = cv2.resize(cv2.imread(f'{PL}/{n}_mask.png', cv2.IMREAD_UNCHANGED).astype(np.float32), (W, H)); m /= m.max(); sky = 1-m[..., 3]; sea = np.where(m[..., 3] > .5, m[..., 0], 0); e = lambda q, k: cv2.GaussianBlur(cv2.erode(q, np.ones((k, k))), (0, 0), k/3.); S_ = e(sky, 5); return S_, e(sea.astype(np.float32), 5), 1-sky
def smoke(t, x0, y0, rise, width, spread, k, seed=7, scale=1.):
    """Billowing halahala vapour: returns density and inner glow. Grows upward from (x0, y0)."""
    x, y = XX[::2, ::2], YY[::2, ::2]; h = np.clip((y0-y)/H, -.2, 2); w1 = samp(tex(seed), x*.5*scale, y*.5*scale+t*120)-.5; w2 = samp(tex(seed+1), x*.6*scale+300, y*.55*scale+t*160)-.5
    n = samp(tex(seed+2), (x+w1*260)*.62*scale, (y+w2*220)*.62*scale+t*230)*.65 + samp(tex(seed+3), (x+w2*160)*1.5*scale, (y+w1*140)*1.5*scale+t*330)*.35
    wd = width+spread*np.maximum(h, 0)**.8; col = np.exp(-(np.abs((x-x0+w1*150*(1+3*np.maximum(h, 0)))/wd)**2.4)); top = S(h, rise+.12, rise-.22); base = S(h, -.05, .02); d = np.clip((n*1.5-.36)*col*top*base*1.7, 0, 1)**1.15*k; q = cv2.GaussianBlur(d, (0, 0), 5); q2 = cv2.GaussianBlur(d, (0, 0), 16); sh = np.clip(.42+2.2*(q-np.vstack([q2[22:], np.repeat(q2[-1:], 22, 0)])), 0, 1)*(1-.45*np.clip(h/.6, 0, 1)); gl = np.exp(-np.maximum(h, 0)*3.2)*col*base*top*k
    return cv2.resize(d, (W, H)), cv2.resize(gl*(.35+n), (W, H)), cv2.resize(sh, (W, H))
def poison(img, t, *a, glow=1., body=.9, front=None, **k):
    d, g, s = smoke(t, *a, **k); m = 1. if front is None else front; d = d*m; e = (s**1.5)[..., None]; c = np.array([.060, .040, .022], np.float32)*(1-e) + e*np.array([.36, .66, .16], np.float32)*(.35+.65*glow) + (g**1.6)[..., None]*np.array([.30, .85, .12], np.float32)*.55*glow; o = img*(1-d[..., None]*body) + c*d[..., None]*body; return screen(o, (g*glow*.30*m)[..., None]*np.array([.42, 1., .12], np.float32))
def sparks(img, t, t0, x, y, n, sp, col, g=520, seed=2, life=1.6, size=2.):
    if t < t0: return img
    r = np.random.default_rng(seed); L = np.zeros((H//2, W//2), np.float32)
    for i in range(n):
        b = r.uniform(0, life); a = (t-t0-b) % life; an = r.uniform(-2.75, -.4); v = sp*r.uniform(.4, 1.)
        if t-t0 < b: continue
        px, py = x+r.normal()*90+math.cos(an)*v*a*.6, y+math.sin(an)*v*a+g*a*a; cv2.circle(L, (int(px*8), int(py*8)), int(size*8*r.uniform(.4, 1.2)), float(1-a/life), -1, cv2.LINE_AA, 4)
    return screen(img, cv2.resize(cv2.GaussianBlur(L, (0, 0), .9), (W, H))[..., None]*np.array(col, np.float32))
def ganga(p, t, n, box):                                 # light running down the falling water
    x0, x1, y0, y1 = box; c = p[..., :3]; m = S(c.min(2), .22, .42)*S(XX, x0, x0+30)*S(XX, x1, x1-30)*S(YY, y0, y0+30)*S(YY, y1, y1-60); q = samp(tex(9), XX*3.2, YY*.55-t*620); p = p.copy(); p[..., :3] *= (1+(q*1.5-.72)*m)[..., None]; return p
def world(t, z, blur=0, dx=0, dark=1., cy=.42):
    b = plate('bg')[..., :3]; b = cv2.GaussianBlur(b, (0, 0), blur) if blur else b; return mist(view(b, z, cy=cy, dx=dx)*dark, t, 1250, .55, (.42, .30, .20))
# ---- shots
def sA(t, u, d):
    z = 1.02+.10*S(u, 0, d)+.012*u; f = alive('A', t, .8); bl = np.interp(u, [1.55, 1.63, 1.70, 1.82], [0, 1, 1, 0])
    if bl > 0: s = plate('A_shut_full'); m = cv2.GaussianBlur(((XX > 250) & (XX < 830) & (YY > 800) & (YY < 1000)).astype(np.float32), (0, 0), 14)[..., None]*bl; f = f*(1-m)+s*m
    f = ganga(f, t, 'A', (-60, 335, -60, 660)); fl = 1+.10*math.sin(t*9)+.06*math.sin(t*23); w = np.array([1, fl, 1], np.float32); f[..., :3] *= 1+(w-1)*S(YY, 400, 1500)[..., None]
    b = aura(world(t, 1.45, 5, dark=.55), t, 530, 640, 610, .42); o = over(view(b, 1+.05*S(u, 0, d)), view(f, z, .5, .47)); return poison(snow(o, t, 90), t, 560, 2080, .42, 420, 700, .55, glow=.8, scale=.8)
def sB(t, u, d):
    z = 1.0+.13*S(u, -.4, d+.3); o = over(world(t, 1.7, 9, dark=.4), view(alive('B', t, .9, .5), z, .5, .52)); y = 960; o = poison(o, t, 560, y-75, .30, 70, 260, .75*S(u, -.3, .8), glow=.9, scale=1.5); p = .5+.5*math.sin(t*5.2); g = np.exp(-(((XX-560)/230)**2+((YY-y)/150)**2)); return screen(o, g[..., None]*np.array([.30, .75, .10], np.float32)*(.16+.18*p))
@cache
def fill(n, which):                                      # extend sky (or sea) behind the solids, so motion never drags edges
    p = plate(n)[..., :3]; m = masks(n)[which]; m = (m > .9).astype(np.float32)[..., None]; o = p*m; a = m.copy()
    for s in (4, 12, 36, 110, 300):
        q = cv2.GaussianBlur(cv2.resize(p*m, (W//4, H//4)), (0, 0), s/4); w = cv2.GaussianBlur(cv2.resize(m, (W//4, H//4)), (0, 0), s/4); v = cv2.resize(q/np.maximum(w, 1e-4)[..., None], (W, H)); k = np.clip(cv2.resize(w, (W, H))*8, 0, 1)[..., None]*(1-a); o += v*k; a += k
    return o/np.maximum(a, 1e-3)
def glint(t, scale=1.):                                  # sun broken up on moving water, finer toward the horizon
    v = (YY-1050)/500; q = 1/np.maximum(.25+v, .25)*scale; return np.clip(samp(tex(12), XX*1.1*q+t*30, YY*4.6*q+t*46)*samp(tex(13), XX*1.5*q-t*36, YY*5.2*q-t*20)*2.9-1.12, 0, 1)
def sea(n, t, vsky=(9, 0), vsea=(-26, 5), amp=5., gl=(.45, .75, 1.)):
    p = plate(n)[..., :3]; sk, se, so = masks(n); one = np.ones((H, W), np.float32); o = p*(1-sk-se)[..., None] + flow(fill(n, 0), one, *vsky, t, 5.)*sk[..., None] + flow(fill(n, 1), one, *vsea, t, 2.4)*se[..., None]; q = screen(o, (glint(t)*se)[..., None]*np.array(gl, np.float32)*.55); return cv2.remap(q, XX+se*amp*np.sin(YY/21.+t*2.6), YY+se*amp*1.4*np.sin(XX/75.+YY/40.-t*2.2), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
beatk = lambda t: max(0., math.exp(-((t-(st[1]-.05)) % .92)*5.5))
def sC(t, u, d):
    o = sea('C', t); o = mist(o, t, 1260, .50, (.42, .46, .56), 30); o = sparks(o, t, st[1]-2, 540, 1180, 220, 330, (.95, .95, 1.), size=1.8); k = beatk(t); return view(o, 1.20+.14*S(u, 0, d)+.006*k, .47, .66, 7*math.sin(2*math.pi*(t-st[1])/1.84), 3*k)
def sD(t, u, d):
    o = sea('D', t, (12, 0), (-30, 8)); o = sparks(o, t, st[1], 700, 1220, 160, 360, (.9, .93, 1.), seed=5, size=2.2); k = beatk(t); return view(o, 1.12-.07*S(u, 0, d)+.006*k, .55, .5, 12*math.sin(2*math.pi*(t-st[1])/1.84), 4*k)
def sE(t, u, d):
    r = t-B['rise']; k = float(S(r, -.05, .5)); o = sea('E', t, (22, -4), (-46, 14), 5+7*k, (.35, .85, .30)); lum = o.mean(2, keepdims=True); o = (o*.62+lum*.38)*np.array([1.12, .80, .80], np.float32); o = o*(.40+.75*k)*(1-(1-k)*.5) + lum*(1-k)*.5*np.array([.42, .34, .28], np.float32); sk, se, so = masks('E')
    if r > -.1: o = poison(o, t, 540, 1330, .10+.95*float(S(r, 0, 2.4)), 190, 780, k, glow=.72*k, body=.96); o = sparks(o, t, B['rise'], 540, 1250, 260, 760, (.45, 1., .35), size=2.4)
    fl = math.exp(-max(r, 0)*4) if r > 0 else 0; o = screen(o, np.ones(3, np.float32)*np.array([.25, .6, .2], np.float32)*fl*.7); sh = (14*math.exp(-max(r, 0)*1.3)+2.5)*(r > 0); close = float(S(t, en[3], en[4]-1.3))
    return view(o*(1-.35*close), 1.05+.05*S(u, 0, d)+.16*close, .5, .55, sh*math.sin(t*51), sh*math.sin(t*43+1))
def bust(n, t, z, zb, pw, extra=None, col=(1., .66, .42), R=392):
    b = aura(world(t, zb), t, 512, 762, R, pw, col); f = ganga(alive(n, t), t, n, (270, 500, 270, 690)); f = f if extra is None else extra(f); return over(view(b, (z-1)*.55+1), view(f, z))
def sF(t, u, d):
    o = bust('F', t, 1.0+.20*(1-(1-min(u/d, 1))**3), 1.03, .55); fr = S(YY, 1120, 1500); o = poison(o, t, 120, 2050, .62, 200, 420, .7, glow=.8, front=fr); o = poison(o, t+9, 980, 2050, .60, 200, 420, .7, glow=.8, seed=17, front=fr); k = math.exp(-u*5); return screen(snow(o, t), np.ones(3, np.float32)*.35*k)
def sG(t, u, d):
    a = t-B['gulp']; g = 1-float(S(a, -.05, .45)); f = alive('G', t); c = f[..., :3]; ex = np.maximum(c[..., 1]-.5*(c[..., 0]+c[..., 2])*1.04, 0); f = f.copy(); f[..., 1] -= ex*(1-g*(.82+.18*math.sin(t*8))); f[..., :3] *= 1-.30*(1-g)
    z = 1.04+.16*S(u, 0, d); o = over(aura(world(t, 1.12, 2, dark=.8), t, 540, 700, 400, .35), view(f, z, .5, .42)); o = snow(o, t)
    return poison(o, t, 555, 1130, .15, 40, 120, .6*g, glow=.8, scale=1.6) if g > .01 else o
def sH(t, u, d): o = over(aura(view(world(t, 1.1, 2), 1+.02*u), t, 420, 760, 420, .32), view(alive('H', t, .70, .8), 1.03+.09*S(u, 0, d), .5, .42)); return snow(o, t)
@cache
def vein(): n = samp(tex(11), XX*.9, YY*.9); return np.exp(-(np.abs(n-.5)/.028)**1.2)
def sI(t, u, d):
    k = S(t-B['blue']+.55-(np.hypot((XX-540)/1.0, (YY-1120)/1.3)/330)*.75+(samp(tex(4), XX*.7, YY*.7)-.5)*.5, 0, .35)[..., None]; f = alive('I0', t, .86, .6)*(1-k)+alive('I1', t, .86, .6)*k; o = over(world(t, 1.5, 6, dark=.7), view(f, 1.02+.10*S(u, 0, d), .5, .55)); a = max(0, t-B['blue']); pu = (.35+.65*math.exp(-a*2.2))*float(S(t, B['blue']-.2, B['blue']+.15)); g = np.exp(-(((XX-540)/300)**2+((YY-1130)/230)**2)); return snow(screen(o, g[..., None]*np.array([1., .36, .06], np.float32)*.38*pu), t, 90)
def sJ(t, u, d):
    s0 = st[9]+.25; e = float(np.interp(t, [s0, s0+.9], [0, 1])); e = e*e*(3-2*e); z = 1.15-.13*float(S(u, 0, d)); pw = .5+.35*float(S(t, B['name']-.1, B['name']+.5))*math.exp(-max(0, t-B['name'])*.35)+.25*float(S(t, en[9]-.3, en[9]+1.2))
    f = (lambda f: f) if e == 0 else (lambda f: f*(1-e)+ganga(alive('K', t), t, 'K', (270, 500, 270, 690))*e); o = bust('J', t, z, 1.05, pw, f); y = .42*H+(1165-.42*H)*z; g = np.exp(-(((XX-540)/210)**2+((YY-y)/130)**2)); o = screen(o, g[..., None]*np.array([1., .34, .05], np.float32)*(.16+.07*math.sin(t*1.6)))
    return snow(o, t, 150)
def sP(t, u, d):                                          # payoff 1: close, the eyes shut
    e = float(S(u, .25, 1.15)); z = 1.52+.10*S(u, 0, d); f = lambda f: f*(1-e)+ganga(alive('K', t), t, 'K', (270, 500, 270, 690))*e; o = bust('J', t, z, 1.25, .55, f); y = .42*H+(1165-.42*H)*z; g = np.exp(-(((XX-540)/300)**2+((YY-y)/180)**2)); return snow(screen(o, g[..., None]*np.array([1., .34, .05], np.float32)*(.16+.07*math.sin(t*1.6))), t, 110)
def sQ(t, u, d):                                          # payoff 2: the world he saved, calm and golden
    o = sea('C', t, (7, 0), (-12, 2), 2.5, (.45, .80, 1.)); o = o*np.array([.86, 1.02, 1.14], np.float32)*1.12; s = np.exp(-(((XX-250)/420)**2+((YY-900)/300)**2)); return view(mist(screen(o, s[..., None]*np.array([.25, .55, .95], np.float32)*.5), t, 1240, .35, (.45, .62, .85)), 1.42-.10*S(u, 0, d), .47, .60)
def sK(t, u, d): return snow(screen(bust('K', t, 1.10-.09*float(S(u, -.3, d)), 1.05, .5+.45*float(S(u, .2, 1.4))), np.exp(-(((XX-540)/210)**2+((YY-1190)/130)**2))[..., None]*np.array([1., .34, .05], np.float32)*(.18+.08*math.sin(t*1.6))), t, 150)
names = {w['w'].strip('.,:').lower(): w for w in WD}
CUT = [(0, sA), (names['drinking']['s']-.12, sB), (st[1]-.2, sC), (st[2]-.15, sD), (st[3]-.15, sE), (B['step']-.02, sF), (st[5]-.18, sG), (st[6]-.25, sH), (st[7]-.1, sI), (st[8]-.2, sJ), (st[9]-.12, sP), ([w for w in WD if w['w'] == 'so' and w['line'] == 9][0]['s']-.1, sQ), (en[9]+.12, sK), (D+1, None)]
# ---- words on screen
F1 = ImageFont.truetype(FT+'Poppins-SemiBold.ttf', 76); GOLD = (255, 205, 92); 
def chunks():
    out = []
    for l in range(len(LN)):
        c = []
        for w in [w for w in WD if w['line'] == l]:
            if c and (len(c) >= 4 or len(' '.join(x['w'] for x in c+[w])) > (24 if l == 8 else 19)): out.append(c); c = []
            c.append(w)
            if w['w'][-1] in '.,:!?': out.append(c); c = []
        if c: out.append(c)
    return [(c, c[0]['s']-.04, min((lambda n: n if n-c[-1]['e'] < .75 else c[-1]['e']+.3)((out[i+1][0]['s']-.05) if i+1 < len(out) else 1e9), next(st[l]-.24 for l in [c[0]['line']+1]) if c[0]['line']+1 < len(st) and (i+1 == len(out) or out[i+1][0]['line'] != c[0]['line']) else 1e9)) for i, c in enumerate(out)]
CH = chunks()
def textlayer(items, blur=9, k=.85):                      # [(text, font, xy, colour, stroke)] over a soft shadow
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); [d.text(p, s, font=f, fill=c+(255,), stroke_width=sw, stroke_fill=(8, 10, 18, 235)) for s, f, p, c, sw in items]; a = np.asarray(im, np.float32)/255; sh = cv2.GaussianBlur(a[..., 3], (0, 0), blur)*k; return a, np.clip(sh*1.4, 0, .8)
def put(o, layer, k):
    a, sh = layer; o = o*(1-(sh*k)[..., None]); al = a[..., 3:]*k; return o*(1-al)+a[..., 2::-1]*al
@cache
def capt(i, j):
    c = CH[i][0]; ws = [w['w'] for w in c if not w['w'].startswith('Neelkanth')]; sp = F1.getlength(' '); wd = [F1.getlength(w) for w in ws]; rows = [[]]; x = 0
    for q, w in enumerate(wd):
        if x+w > 860 and rows[-1]: rows.append([]); x = 0
        rows[-1].append(q); x += w+sp
    it = []; y = 1400-(len(rows)-1)*50+(165 if CH[i][0][0]['line'] == 8 and CH[i][0][0]['s'] > B['name'] else 0)
    for r in rows:
        x = (W-sum(wd[q] for q in r)-sp*(len(r)-1))/2
        for q in r: it.append((ws[q], F1, (x, y), GOLD if q == j else (255, 255, 255), 5)); x += wd[q]+sp
        y += 98
    return textlayer(it)
@cache
def title():
    f = ImageFont.truetype(FT+'Cinzel.ttf', 112); f.set_variation_by_axes([700]); g = ImageFont.truetype(FT+'TiroDevanagariSanskrit-Regular.ttf', 96); a, b = 'NEELKANTH', 'नीलकण्ठ'; return textlayer([(a, f, ((W-f.getlength(a))/2, 1310), (255, 214, 120), 3), (b, g, ((W-g.getlength(b))/2, 1430), (214, 232, 255), 3)], 14)
@cache
def grain(i): return np.random.default_rng(i).normal(size=(H, W, 1)).astype(np.float32)*.011
VIG = (1-.40*np.clip(np.hypot((XX-W/2)/(W*.86), (YY-H*.47)/(H*.68)), 0, 1.3)**2.6)[..., None]
_last = [None]
def _shot(j):                                            # free the previous shot's images
    if _last[0] != j:
        for k in [k for k in _c if k[0] in ('plate', 'hairmask', 'masks', 'fill', 'capt')]: del _c[k]
        _last[0] = j
def frame(i):
    t = i/FPS; j = max(q for q in range(len(CUT)-1) if t >= CUT[q][0]-1e-6); a, f = CUT[j]; _shot(j); o = f(t, t-a, CUT[j+1][0]-a if j < len(CUT)-2 else D-a); o = np.clip(o, 0, 1).astype(np.float32)
    h = cv2.resize(np.clip(o-.60, 0, 1), (W//4, H//4), interpolation=cv2.INTER_AREA); o = screen(o, cv2.resize(cv2.GaussianBlur(h, (0, 0), 9)*.8+cv2.GaussianBlur(h, (0, 0), 28)*.8, (W, H))); o = np.clip(o, 0, 1)**.90*VIG; o = o+grain(i % 6)
    if t > B['name']: k = float(S(t, B['name'], B['name']+.35)*S(t, st[9]-.1, st[9]-.45)); o = put(o, title(), k) if k > 0 else o
    for q, (c, s, e) in enumerate(CH):
        if c[-1]['w'].startswith('Neelkanth'): c = c[:-1]; e = min(e, B['name']+.02)
        if not c: continue
        if s <= t < e: act = max([n for n, w in enumerate(c) if t >= w['s']-.04] or [0]); o = put(o, capt(q, act), float(S(t, s-.01, s+.09)))
    o = o*float(S(t, -.02, .12))*float(S(t, D-.05, D-1.1)); return (np.clip(o, 0, 1)*255+.5).astype(np.uint8)
def prep():                                             # paste the eyes-shut crop back into a full frame
    if not os.path.exists(PL+'/A_shut_full.png') and os.path.exists(PL+'/A_shut.png'):
        a = cv2.imread(PL+'/A.png', -1); s = cv2.imread(PL+'/A_shut.png', -1); h, w = a.shape[:2]; x = int(round(.2*w)); y = h-int(round(.66*h)); a[y:y+s.shape[0], x:x+s.shape[1]] = s; cv2.imwrite(PL+'/A_shut_full.png', a)
if __name__ == '__main__':
    prep()
    if sys.argv[2] == 'sheet':
        with Pool(4) as p: fr = p.map(frame, [int(float(x)*FPS) for x in sys.argv[4].split(',')], 1)
        k = 6; w = int(sys.argv[5]) if len(sys.argv) > 5 else 320; fr = [cv2.resize(f, (w, w*16//9), interpolation=cv2.INTER_AREA) for f in fr]; fr += [fr[0]*0]*(-len(fr) % k); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(fr[r:r+k]) for r in range(0, len(fr), k)]))
    else:
        n = int(D*FPS); ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', HERE+'/data/mix.wav', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', sys.argv[2]], stdin=subprocess.PIPE)
        with Pool(3) as p:
            for i, f in enumerate(p.imap(frame, range(n), 8)):
                ff.stdin.write(f.tobytes())
                if i % 100 == 0: print(i, '/', n, flush=True)
        ff.stdin.close(); ff.wait(); print('DONE')
