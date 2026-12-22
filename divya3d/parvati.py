"""Parvati. build(...) adds her to the current scene; python parvati.py out.png [width] [samples] renders a portrait."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shiva import *
F = 'macrodetails/universal-female-young-averagemuscle-'
MORPH_P = {'macrodetails/caucasian-female-young': .5, 'macrodetails/asian-female-young': .2, 'macrodetails/african-female-young': .3, F+'averageweight': .75, F+'minweight': .25,
  'eyes/~eye-scale-incr': 1.05, 'eyes/~eye-height2-incr': .5, 'eyes/~eye-corner2-up': .45, 'nose/nose-width3-decr': .3, 'nose/nose-width2-decr': .3, 'nose/nose-point-width-decr': .4, 'nose/nose-scale-horiz-decr': .2,
  'mouth/mouth-upperlip-volume-incr': .4, 'mouth/mouth-lowerlip-volume-incr': .45, 'mouth/mouth-cupidsbow-incr': .5, 'mouth/mouth-angles-up': .35, 'cheek/~cheek-bones-incr': .35, 'cheek/~cheek-volume-incr': .15,
  'chin/chin-width-decr': .3, 'head/head-oval': .6, 'eyebrows/eyebrows-angle-up': .25}

def skin_p(EZ):
    g = G('parvati_skin'); R = g.attr('rest', 'Vector'); x, y, z = g.n('SeparateXYZ', {0: R}).outputs; M = g.math; mid = g.noise(R, 55, 6, .65); fine = g.noise(R, 420, 4, .6)
    col = g.mix(mid, (.46, .245, .135), (.56, .32, .19)); col = g.mix(M('MULTIPLY', g.attr('warm'), .4), col, (.55, .20, .13)); col = g.mix(M('MULTIPLY', g.attr('lips'), .9), col, (.33, .055, .055))
    col = g.mix(M('MULTIPLY', g.attr('lidline'), .8), col, (.012, .008, .008)); front = g.ramp(y, -.07, -.09)
    d = M('SQRT', M('ADD', M('MULTIPLY', x, x), M('POWER', M('SUBTRACT', z, EZ + .021), 2.))); col = g.mix(M('MULTIPLY', g.ramp(d, .0050, .0043), front), col, (.42, .004, .008))
    sind = M('MULTIPLY', g.ramp(M('ABSOLUTE', x), .0035, .0018), g.ramp(z, EZ + .072, EZ + .076)); col = g.mix(M('MULTIPLY', g.attr('scalp'), .85), col, (.03, .018, .012)); col = g.mix(sind, col, (.50, .015, .012))
    h = M('ADD', M('MULTIPLY', g.n('TexVoronoi', {'Vector': R, 'Scale': 1100}, feature='F1').outputs[0], .5), M('MULTIPLY', fine, .6))
    g.principled({'Base Color': col, 'Roughness': M('SUBTRACT', g.ramp(fine, .3, .7, .50, .62), M('MULTIPLY', g.attr('lips'), .16)), 'Normal': g.bump(h, .32, .0005), 'Subsurface Weight': .34, 'Subsurface Radius': (1., .35, .18), 'Subsurface Scale': .006, 'Coat Weight': .08, 'Coat Roughness': .3}); return g.m

def build_p(detail=3, lids=.12, head=(2, 0, 0), neck=(2, 0, 0), gaze=(0, -1.6, 0), hand=None, place=None, veil=True):
    """place = (location, yaw degrees). hand targets are in HER space (use to_her)."""
    before = set(bpy.data.objects); rng = np.random.default_rng(17); B = Body(MORPH_P); B.rig()
    lips = np.clip(B.mask('mouth/mouth-upperlip-volume-incr', 'mouth/mouth-lowerlip-volume-incr')*1.5 - .12, 0, 1); warm = np.clip(B.mask('nose/nose-point-width-incr', 'cheek/l-cheek-bones-incr', 'cheek/r-cheek-bones-incr')*.7, 0, 1)
    eo = B.eyes(); ev = np.array([v.co for v in eo.data.vertices]); bpy.data.objects.remove(eo); E = {}
    for s in (1, -1): q = ev[ev[:, 0]*s > 0]; lo, hi = q.min(0), q.max(0); r = (hi[2]-lo[2])/2; E[s] = (np.array([(lo[0]+hi[0])/2, lo[1]+r*1.03, (lo[2]+hi[2])/2]), r)
    EZ = float(E[1][0][2]); c0 = np.array([0, -.04, EZ + .018]); hl = lambda az: np.interp(np.abs(az), [0, 25, 48, 68, 84, 105, 135, 180], [37, 35, 27, 15, 0, -14, -30, -38])
    d = B.co - c0; az = np.degrees(np.arctan2(d[:, 0], -d[:, 1])); el = np.degrees(np.arctan2(d[:, 2], np.hypot(d[:, 0], d[:, 1]))); scalp = np.clip((el - hl(az))/5 + .3, 0, 1)*(np.linalg.norm(d, axis=1) < .2)
    lid = np.zeros(len(B.co)); lash = {}
    for k in 'lr':
        for w in (1, 2):
            i = np.unique(np.concatenate([B.faces[f][0] for f in B.groups[f'helper-{k}-eyelashes-{w}']])); lash[k, w] = i
            for p in B.co[i]: lid = np.maximum(lid, np.exp(-(np.linalg.norm(B.co-p, axis=1)/.0024)**2))
    body = B.mesh('p_body', ['body'], attrs=dict(lips=lips, warm=warm, scalp=scalp, lidline=lid)); body.data.materials.append(skin_p(EZ))
    B.pose({'upperarm01.L': (0, 34, 0), 'upperarm01.R': (0, -34, 0), 'neck01': neck, 'head': head}); B.lids(lids); H = B.arm.pose.bones['head'].matrix @ B.arm.data.bones['head'].matrix_local.inverted(); hp = lambda p: np.array(H @ Vector(p)); H3 = np.array(H.to_3x3())
    if hand: B.hand('L', **hand)
    sf0 = Surface(body); used = np.unique(np.concatenate([B.faces[f][0] for f in B.groups['body']])); rest = B.co[used]; from scipy.spatial import cKDTree
    kd = cKDTree(sf0.v)
    def rst(p): d_, i_ = kd.query(np.array(p), 5); w_ = 1/(d_ + 1e-5)**2; return (rest[i_]*w_[:, None]).sum(0)/w_.sum()   # where this point sits on the unposed body
    em = eyemat((.10, .045, .02))
    for s in (1, -1): c, r = E[s]; eyeball(hp(c), r, hp(c)*[.93, 0, 1] + np.array(gaze), em)
    brows_lashes(B, E, lash, H, hp, sf0, lids, rng, hairmat('browp', .97, .3, .3), .62, 1.15)
    sh = np.array(B.arm.data.bones['upperarm01.L'].head_local); nz = EZ - .20
    # silk blouse, then the sari's pallu across it
    el = np.array(B.arm.data.bones['lowerarm01.L'].head_local); ua = (el-sh)/np.linalg.norm(el-sh); arm = lambda r: (np.array([abs(r[0]), r[1], r[2]]) - sh) @ ua
    def bl(p):
        r = rst(p); al = arm(r); p = r if abs(r[0]) > sh[0]*.8 else p; neckc = math.hypot(p[0]*1.05, p[2]-(nz+.045)) - (.098 if p[1] < .02 else .085); low = .115 - al if abs(r[0]) > sh[0]*.95 else 9; return min(neckc, low, sh[2] + .06 - p[2])
    zone = lambda c: EZ - .62 < rst(c)[2] < EZ - .10
    A1 = garment('blouse', sf0, bl, silk('blouse', (.035, .22, .10), hem=.012), .0035, 1, zone=zone); sf1 = Surface(body, A1)
    def pal(p):
        xc = np.interp(p[2], [nz-.42, nz-.16, nz, nz+.06], [-.10, -.005, .083, .095]) if p[1] < .02 else .095; return min(.060 + .004*noise.noise(Vector(p)*15) - abs(p[0]-xc), sh[2] + .07 - p[2], (.03 - arm(rst(p)))*1.)
    A2 = garment('pallu', sf1, pal, silk('pallu', (.44, .012, .028), hem=.016), .0045, 2, .009, zone=zone); sf = Surface(body, A1, A2); hs = Surface(body); nb = len(sf0.v); chest = sf.only(lambda i: i >= nb or (abs(rest[i][0]) < sh[0]*1.05))
    # hair: combed from a centre parting back over the ears
    c0 = hp(c0); h = Hair(5); dv = lambda a, e: H3 @ np.array([math.sin(math.radians(a))*math.cos(math.radians(e)), -math.cos(math.radians(a))*math.cos(math.radians(e)), math.sin(math.radians(e))]); u = np.linspace(0, 1, 20)
    for s in (1, -1):
        for _ in range(9000):
            th = rng.uniform(37, 175); st = H3 @ np.array([s*rng.uniform(.004, .03), -math.cos(math.radians(th)), math.sin(math.radians(th))]); k = (th-37)/138; end = dv(s*(rng.uniform(98, 122) + 40*k), rng.uniform(-34, -10)); mid = dv(s*np.interp(k, [0, .4, 1], [62, 88, 150]), np.interp(k, [0, .4, 1], [21, 36, 15]) + rng.normal()*3); P = []; off = .0012 + .010*rng.uniform()**1.5
            for t in u:
                q = st*(1-t)**2 + mid*2*t*(1-t)*1.15 + end*t*t; q /= np.linalg.norm(q); hit = hs.ray(c0 + q*.3, -q); hit = c0 + q*.1 if hit is None else hit; P.append(hit + q*(off*math.sin(min(1, t*5)*math.pi/2) + .010*math.sin(math.pi*t)))
            h.strand(smooth(np.array(P), 2), .00005, .00004)
    for s in (1, -1):
        for k in range(9):
            a = s*rng.uniform(100, 140); q = dv(a, rng.uniform(-25, -5)); p = hs.ray(c0 + q*.3, -q)
            if p is None: continue
            P = spline([p + q*.004, p + q*.016 + [0, 0, -.03], [s*rng.uniform(.075, .10), .0, nz + .035], [s*rng.uniform(.085, .115), -.075, nz - .06], [s*rng.uniform(.075, .11), -.11, nz - .20], [s*rng.uniform(.07, .10), -.10, nz - .33]], 60); h.lock(smooth(chest.push(P, .006), 4), .0066*np.interp(np.linspace(0, 1, 60), [0, .1, .85, 1], [.7, 1, .8, .1]), 420, 1.2, .10, fly=.05)
    h.build('p_hair', hairmat('p_hair', .95, .45, .26))
    # ---- gold
    gd = gold('gold_p', (.95, .62, .24), 1.3, .18, .14, .4); red = G('ruby'); red.principled({'Base Color': (.45, .004, .012), 'Roughness': .06, 'Coat Weight': 1., 'Emission Color': (.8, .01, .02), 'Emission Strength': .12}); prl = G('pearl'); prl.principled({'Base Color': (.82, .77, .68), 'Roughness': .22, 'Coat Weight': .8, 'Sheen Weight': .3, 'Subsurface Weight': .2, 'Subsurface Scale': .002})
    def ball(m, n): bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1); o = bpy.context.object; me = o.data; me.shade_smooth(); me.materials.append(m.m if hasattr(m, 'm') else m); bpy.data.objects.remove(o); return me
    pe, ru, go = ball(prl, 'p'), ball(red, 'r'), ball(gd, 'g'); put = lambda me, p, sc: (lambda o: (setattr(o, 'location', p), setattr(o, 'scale', sc if hasattr(sc, '__len__') else [sc]*3)))(link(bpy.data.objects.new('jewel', me)))
    def on(a, e, lift): q = dv(a, e); p = hs.ray(c0 + q*.3, -q); return p + q*lift, q
    arc = [on(a, 44 - .10*abs(a), .0145)[0] for a in np.linspace(-100, 100, 60)]; arc = smooth(np.array(arc), 6); tube('band', arc, .0048, .0026, gd, 20); up = H3 @ np.array([0, 0, 1.]); beads('pearls', arc + up*.0062 , .0021, pe, 1); beads('pearls', arc - up*.0056, .0019, pe, 2)
    for a in np.linspace(-78, 78, 13):                                        # lotus-petal crown
        p, q = on(a, 44 - .10*abs(a), .0145); hgt = .062*(1 - .62*(abs(a)/78)**1.3); w = .0100; t = np.linspace(0, 1, 30)[:, None]; lean = q*[1, 1, 0]; P = p + up*hgt*t + lean*.010*np.sin(t*2.4)
        tube('petal', P, w*np.sin(np.pi*np.clip(t[:, 0]*.86+.14, 0, 1))**.75 + .0004, .0016, gd, 20, up=q); put(ru, P[9] + q*.0022, (.0031, .0022, .0044)); put(pe, P[-1], .0026)
    tk = np.array([on(0, e, .0045 if e < 40 else .010)[0] for e in np.linspace(62, 25, 26)]); beads('tikka', tk, .0016, go, 3); p = tk[-1] - up*.004; put(gd and go, p, (.0068, .0024, .0068)); put(ru, p + H3 @ np.array([0, -.0022, 0]), (.0036, .0018, .0036)); put(pe, p - up*.0095, .0024)
    le = B.co[np.where(B.mask('ears/l-ear-lobe-incr') > .75)[0]].mean(0)
    for s in (1, -1):
        p = hp(le*[s, 1, 1]) + np.array([s*.004, -.003, -.002]); put(go, p, (.0068, .0068, .0068)); put(ru, p + [s*.003, -.0055, 0], .0030); t = np.linspace(0, 1, 26); tube('jhumka', p + np.array([0, 0, -.010]) + np.array([0, 0, -.017])*t[:, None], np.interp(t, [0, .1, .5, .9, 1], [.001, .004, .0092, .0118, .0125]), mat=gd, seg=36)
        for an in np.linspace(0, 6.283, 15)[:-1]: put(pe, p + [.0118*math.cos(an), .0118*math.sin(an), -.0295], .0019)
    ns = hp(E[1][0]*[.36, 0, 1] + [0, -.150, -.0435]); hit = hs.ray(ns + [.05, -.02, 0], [-1, .4, 0]); q = np.linspace(0, 2*np.pi, 50)
    if hit is not None: put(go, hit + [.0008, -.0008, 0], .0019)
    def drape(w, drop, gap):
        t = np.linspace(0, 2*np.pi, 170, endpoint=False); fr = (1+np.cos(t))/2; P = np.stack([w*np.sin(t)*(1-.25*fr**3), np.where(fr > .5, -.16, .05), nz + .032 - drop*fr**1.5], 1); Q = []
        for p, f in zip(P, fr):
            a = chest.ray([p[0], -.6, p[2]], [0, 1, 0]) if f > .32 else chest.ray([p[0], p[1], p[2]+.18], [0, 0, -1]); Q.append(p if a is None else a + ([0, -gap, 0] if f > .32 else [0, 0, gap]))
        Q = np.array(Q); Q = np.vstack([Q, Q[:1]]); return smooth(chest.push(smooth(Q, 12), gap), 3)
    c1 = drape(.066, .030, .004); beads('choker', c1, .0040, go, 4); c2 = drape(.069, .043, .003); beads('choker', c2, .0024, pe, 5); c3 = drape(.080, .100, .0045); beads('haar', c3, .0042, go, 6); c4 = drape(.088, .165, .004); beads('haar', c4, .0034, pe, 7)
    for C, n, k in ((c1, 13, 1.), (c3, 15, 1.25)):
        i = np.where((C[:, 1] < -.03))[0]; i = np.concatenate([i[i > len(C)//2], i[i <= len(C)//2]]); 
        for j in i[np.linspace(4, len(i)-5, n).astype(int)]: p = C[j] + np.array([0, -.002, -.0085*k]); put(go, p, (.0040*k, .0020, .0056*k)); put(ru, p + [0, -.0016, 0], (.0022*k, .0014, .0034*k)); put(pe, p + [0, 0, -.0076*k], .0018)
    if veil:                                                                   # the sari's end drawn over the back of the head
        nu, nv = 121, 90; V = []; 
        for i, a in enumerate(np.linspace(-1, 1, nu)):
            for t in np.linspace(0, 1, nv):
                e = np.interp(t, [0, .42, 1], [62, 20, 0]); aa = a*np.interp(t, [0, .42, 1], [92, 104, 100]); fo = .004*math.sin(a*34 + 3*t) + .003*math.sin(a*71)
                if t < .42 or True:
                    q = dv(180 + a*np.interp(t, [0, .42], [108, 66]), e) if t < .42 else dv(180 + a*66, 20); p = hs.ray(c0 + q*.3, -q); p = (c0 + q*.1 if p is None else p) + q*(.020 + fo*min(1, t*4))
                    if t >= .42: g2 = (t-.42)/.58; sgn = 1 if a > 0 else -1; p = p + np.array([sgn*.055*abs(a)*g2**.7 + a*.02*g2, .025*g2 + .02*math.sin(g2*3)*(1-abs(a)), -.36*g2]) + np.array([a, 1-abs(a), 0])*fo*2.2*g2
                V.append(p)
        V = np.array(V); Fc = [(i*nv+j, (i+1)*nv+j, (i+1)*nv+j+1, i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]; V = sf.push(V, .012); vm = silk('veil', (.44, .012, .028), hem=.0125); ob = meshob('veil', V, Fc, vm)
        ii, jj = np.meshgrid(np.arange(nu), np.arange(nv), indexing='ij'); hem = np.minimum(np.minimum(ii, nu-1-ii)*.0032, jj*.0042); ob.data.attributes.new('hem', 'FLOAT', 'POINT').data.foreach_set('value', hem.ravel()); m = ob.modifiers.new('t', 'SOLIDIFY'); m.thickness = .0012; ob.modifiers.new('s', 'SUBSURF').render_levels = 1
    sb = Surface(body)
    for sd in 'RL':                                                            # bangles
        pb = B.arm.pose.bones['lowerarm02.'+sd]; c = np.array(pb.tail); A = np.array((pb.tail-pb.head).normalized()); e1 = np.cross(A, [0, 1., .1]); e1 /= np.linalg.norm(e1); e2 = np.cross(A, e1)
        for n, m, w in ((.018, gd, .0022), (.025, None, 0), (.031, gd, .0017), (.037, red.m, .0016), (.043, gd, .0017), (.050, gd, .0024)):
            q = np.linspace(0, 2*np.pi, 60); R = []
            for a in q: dr = e1*math.cos(a) + e2*math.sin(a); hh = sb.ray(c - A*n + dr*.08, -dr); R.append(.03 if hh is None else np.linalg.norm(hh - (c - A*n)))
            R = max(np.percentile(R, 90), .02) + .003; C = c - A*n + (e1*np.cos(q)[:, None] + e2*np.sin(q)[:, None])*R
            beads('bangle', C, .0021, pe, 8) if m is None else tube('bangle', C, w, mat=m, seg=16)
    m = body.modifiers.new('sub', 'SUBSURF'); m.levels = 1; m.render_levels = detail; root = link(bpy.data.objects.new('parvati', None))
    for o in set(bpy.data.objects) - before - {root}:
        if o.parent is None: o.parent = root
    if place: root.location = place[0]; root.rotation_euler = (0, 0, math.radians(place[1]))
    bpy.context.view_layer.update(); return dict(B=B, EZ=EZ, root=root, face=np.array(root.matrix_world @ Vector(hp([0, -.12, EZ]))), head=c0, H=H)

if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); w = int(sys.argv[2]); I = build_p(3 if w > 700 else 2); world(I, flakes=False); shot(I, 'face'); render(sys.argv[1], w, w*16//9, int(sys.argv[3]))
