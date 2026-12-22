"""Shiva, portrait set. python shiva.py out.png [width] [samples] [face|bust]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from body import Body
from kit import *

MORPH = {'macrodetails/caucasian-male-young': .5, 'macrodetails/asian-male-young': .15, 'macrodetails/african-male-young': .35,
  'macrodetails/universal-male-young-maxmuscle-averageweight': .55, 'macrodetails/universal-male-young-maxmuscle-minweight': .35, 'macrodetails/universal-male-young-averagemuscle-averageweight': .1,
  'macrodetails/proportions/male-young-maxmuscle-averageweight-idealproportions': .5,
  'eyes/~eye-scale-incr': .85, 'eyes/~eye-height2-incr': .55, 'eyes/~eye-corner2-up': .35, 'eyes/~eye-eyefold-down': .2,
  'nose/nose-greek-incr': .35, 'nose/nose-width3-decr': .35, 'nose/nose-width2-decr': .3, 'nose/nose-point-width-decr': .3, 'nose/nose-scale-vert-incr': .25,
  'mouth/mouth-upperlip-volume-incr': .35, 'mouth/mouth-lowerlip-volume-incr': .4, 'mouth/mouth-cupidsbow-incr': .5, 'mouth/mouth-angles-up': .5, 'mouth/mouth-scale-horiz-decr': .1,
  'cheek/~cheek-bones-incr': .7, 'cheek/~cheek-volume-decr': .25, 'chin/chin-width-incr': .25, 'chin/chin-prominent-incr': .25, 'chin/chin-bones-incr': .5,
  'head/head-oval': .4, 'mouth/mouth-laugh-lines-in': .25, 'mouth/mouth-philtrum-volume-incr': .3, 'eyes/l-eye-height3-incr': .15, 'cheek/r-cheek-inner-decr': .3, 'mouth/mouth-trans-in': .06, 'nose/nose-nostrils-width-decr': .2, 'eyebrows/eyebrows-angle-up': .2, 'neck/neck-scale-horiz-incr': .25, 'torso/torso-muscle-pectoral-incr': .8, 'torso/torso-muscle-dorsi-incr': .6, 'armslegs/~upperarm-shoulder-muscle-incr': .7, 'armslegs/~upperarm-muscle-incr': .5, 'torso/torso-vshape-incr': .3}

def skin(EZ, throat=.85, tglow=0.):
    """EZ = eye height; every painted mark is placed relative to it, in rest space."""
    g = G('shiva_skin'); R = g.attr('rest', 'Vector'); X = g.n('SeparateXYZ', {0: R}); x, y, z = X.outputs
    M = g.math; big = g.noise(R, 9, 5, .6); mid = g.noise(R, 55, 6, .65); fine = g.noise(R, 420, 4, .6)
    skin = g.mix(big, (.20, .27, .40), (.30, .36, .47))
    ash = g.ramp(M('ADD', M('MULTIPLY', mid, .65), M('MULTIPLY', big, .5)), .50, .72)
    col = g.mix(M('MULTIPLY', ash, .36), skin, (.60, .65, .72))
    # Neelkantha: the blue throat
    dz = M('DIVIDE', M('SUBTRACT', z, EZ - .165), .055); dx = M('DIVIDE', x, .06)
    th = M('MULTIPLY', M('EXPONENT', M('MULTIPLY', M('ADD', M('MULTIPLY', dz, dz), M('MULTIPLY', dx, dx)), -1.)), g.ramp(y, -.01, -.05))
    col = g.mix(M('MULTIPLY', th, throat), col, (.010, .045, .30))
    # warm blood under lips, nose, ears
    col = g.mix(M('MULTIPLY', g.attr('lips'), .85), col, (.23, .115, .145)); col = g.mix(M('MULTIPLY', g.attr('warm'), .28), col, (.42, .20, .24))
    col = g.mix(M('MULTIPLY', g.attr('lidline'), .55), col, (.03, .025, .035))   # kohl
    # tripundra: three ragged lines of ash
    front = M('MULTIPLY', g.ramp(y, -.085, -.105), g.ramp(z, EZ + .020, EZ + .026)); rag = M('MULTIPLY', M('SUBTRACT', g.noise(R, 160, 5, .7), .5), .0052); st = 0.
    bow = M('MULTIPLY', M('MULTIPLY', x, x), -1.6)
    for k in (-1, 0, 1):
        d = M('ABSOLUTE', M('ADD', M('SUBTRACT', M('SUBTRACT', z, EZ + .044 + k*.0092), bow), rag)); st = M('MAXIMUM', st, g.ramp(d, .0034, .0020)) if k > -1 else g.ramp(d, .0034, .0020)
    side = g.ramp(M('ADD', M('ABSOLUTE', x), M('MULTIPLY', rag, 2.)), .050, .040)
    st = M('MULTIPLY', M('MULTIPLY', st, front), M('MULTIPLY', side, g.ramp(g.noise(R, 700, 3, .7), .30, .52, .35, 1.)))
    col = g.mix(st, col, (.86, .85, .82))
    # third eye: closed vertical lid
    ez = M('DIVIDE', M('SUBTRACT', z, EZ + .046), .0155); prof = M('MAXIMUM', M('SUBTRACT', 1., M('MULTIPLY', ez, ez)), 0.)
    w = M('MULTIPLY', prof, .0062); ax = M('ABSOLUTE', x); inside = M('MULTIPLY', g.ramp(M('SUBTRACT', ax, w), .0006, -.0006), M('MULTIPLY', front, g.ramp(prof, .01, .08)))
    slit = M('MULTIPLY', M('MULTIPLY', g.ramp(ax, .00065, .0001), g.ramp(prof, .02, .25)), front)
    col = g.mix(M('MULTIPLY', inside, .8), col, (.20, .21, .30)); col = g.mix(M('MULTIPLY', g.ramp(M('ABSOLUTE', M('SUBTRACT', ax, w)), .0011, .0003), M('MULTIPLY', front, g.ramp(prof, .0, .05))), col, (.045, .035, .06))
    col = g.mix(M('MULTIPLY', g.attr('scalp'), .92), col, (.02, .016, .015))
    # pores, fine creases, ash grit
    vor = g.n('TexVoronoi', {'Vector': R, 'Scale': 900}, feature='F1').outputs[0]; vor2 = g.n('TexVoronoi', {'Vector': R, 'Scale': 330}, feature='DISTANCE_TO_EDGE').outputs[0]
    h = M('ADD', M('MULTIPLY', vor, .5), M('ADD', M('MULTIPLY', g.ramp(vor2, 0, .12), .35), M('MULTIPLY', fine, .8)))
    N = g.bump(h, .55, .0006); N = g.bump(mid, .32, .0014, N); N = g.bump(st, .5, .0006, N)
    lid = M('MULTIPLY', inside, M('SUBTRACT', 1., M('POWER', M('DIVIDE', ax, .0064), 2.))); N = g.bump(M('SUBTRACT', lid, M('MULTIPLY', slit, .6)), .9, .004, N)
    ro = g.ramp(M('ADD', M('MULTIPLY', ash, .6), M('MULTIPLY', fine, .4)), .1, .8, .36, .62); ro = M('SUBTRACT', ro, M('MULTIPLY', g.attr('lips'), .12)); ro = M('MAXIMUM', ro, M('MULTIPLY', st, .85))
    g.principled({'Base Color': col, 'Roughness': ro, 'Normal': N, 'Subsurface Weight': .32, 'Subsurface Radius': (1., .42, .32), 'Subsurface Scale': .0055,
        'Specular IOR Level': .45, 'Coat Weight': .06, 'Coat Roughness': .3, 'Emission Color': g.mix(slit, (.03, .16, 1.), (1., .42, .10)), 'Emission Strength': M('ADD', M('MULTIPLY', slit, 2.2), M('MULTIPLY', M('MULTIPLY', th, tglow), g.ramp(g.noise(R, 38, 5, .7, 1.2), .35, .7, .3, 1.)))})
    return g.m

def eyeball(c, r, gaze, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=1); o = bpy.context.object; o.name = 'eyeball'
    for v in o.data.vertices:                       # pole +z looks forward; cornea bulges
        a = math.acos(max(-1, min(1, v.co.z))); v.co *= 1 + .055*max(0, math.cos(min(a/.52, 1)*math.pi/2))**1.0
    o.data.shade_smooth(); o.scale = [r]*3; o.location = c; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(gaze)-Vector(c)).to_track_quat('Z', 'Y'); o.data.materials.append(mat); return o

def eyemat(iris=(.13, .055, .02)):
    g = G('eye'); P = g.n('TexCoord').outputs['Object']; X = g.n('SeparateXYZ', {0: g.n('VectorMath', {0: P}, operation='NORMALIZE').outputs[0]}); x, y, z = X.outputs; M = g.math
    a = M('ARCCOSINE', z); th = M('ARCTAN2', y, x); R0 = .47
    fib = g.noise(g.n('CombineXYZ', {0: M('MULTIPLY', M('COSINE', th), 1.), 1: M('MULTIPLY', M('SINE', th), 1.), 2: M('MULTIPLY', a, .35)}).outputs[0], 14, 5, .7, .6)
    ic = g.mix(g.ramp(fib, .35, .68), (iris[0]*.25, iris[1]*.2, iris[2]*.2), (iris[0]*2., iris[1]*1.9, iris[2]*1.5))
    ic = g.mix(g.ramp(a, .30, .17, 0, .6), ic, (iris[0]*2.4, iris[1]*1.7, iris[2])); ic = g.mix(g.ramp(a, R0-.10, R0, 0, .9), ic, (.012, .008, .008)); ic = g.mix(g.ramp(a, .175, .155), ic, (0, 0, 0))
    vein = g.ramp(g.noise(P, 6, 8, .72, 1.6), .60, .70, 0, .4); sc = g.mix(M('MULTIPLY', vein, g.ramp(a, .6, 1.2)), (.74, .72, .70), (.55, .12, .09)); sc = g.mix(g.ramp(a, .85, 1.5, 0, .5), sc, (.52, .30, .26))
    col = g.mix(g.ramp(a, R0-.02, R0+.035), ic, sc)
    g.principled({'Base Color': col, 'Roughness': .35, 'Subsurface Weight': .1, 'Subsurface Scale': .002, 'Coat Weight': 1., 'Coat Roughness': .015, 'Coat IOR': 1.45}); return g.m

def snakemat():
    g = G('snake'); U = g.n('SeparateXYZ', {0: g.n('TexCoord').outputs['UV']}); u, v = U.outputs[0], U.outputs[1]; M = g.math
    # overlapping diamond scales
    A = M('ADD', M('MULTIPLY', u, 22.), M('MULTIPLY', v, 210.)); Bb = M('SUBTRACT', M('MULTIPLY', u, 22.), M('MULTIPLY', v, 210.)); f = lambda q: M('ABSOLUTE', M('SUBTRACT', M('FRACT', q), .5))
    e = M('MAXIMUM', f(A), f(Bb)); dome = g.ramp(e, .5, .28); P = g.n('TexCoord').outputs['Object']; n = g.noise(P, 40, 4)
    band = g.ramp(M('SINE', M('ADD', M('MULTIPLY', v, 95.), M('MULTIPLY', n, 4.))), .1, .75)
    c = g.mix(band, (.055, .040, .022), (.30, .20, .075)); belly = g.ramp(M('SINE', M('MULTIPLY', M('ADD', u, .0), 6.2832)), -.55, -.85); c = g.mix(belly, c, (.50, .42, .27)); c = g.mix(g.ramp(dome, .25, 0.), c, (.008, .007, .006))
    g.principled({'Base Color': c, 'Roughness': g.ramp(n, .3, .7, .22, .4), 'Normal': g.bump(dome, .9, .0016), 'Coat Weight': .5, 'Coat Roughness': .18, 'Specular IOR Level': .6}); return g.m

def stripe(p, j=0.):
    """Tiger coat at point p: 0 orange, 1 black, 2 cream."""
    q = Vector(p); w = noise.noise(q*9)*.9 + noise.noise(q*26)*.35; s = math.sin(p[2]*150 + p[0]*38 + w*5.2); th = .42 + .5*noise.noise(q*17 + Vector((5, 2, 1)))
    return 1 if s + j*.35 > th else (2 if noise.noise(q*7 + Vector((9, 9, 9))) + j*.16 > .30 else 0)

def tiger(sf, EZ, rng):
    """A pelt laid over the left shoulder, crossing the chest: conforms to the body, then grows real fur."""
    bm = bmesh.new(); V = [bm.verts.new(v) for v in sf.v]
    zs = EZ - .235
    for f in sf.f:
        c = sf.v[list(f)].mean(0)
        if EZ - .85 < c[2] < EZ - .12 and -.2 < c[0] < .185: bm.faces.new([V[i] for i in f])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    for _ in range(3): bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update(); kill = []
    def cover(p):
        xc = np.interp(p[2], [zs-.45, zs-.18, zs, zs+.08], [-.055, .040, .108, .112]) if p[1] < .02 else .112
        return .054 + .012*noise.noise(Vector(p)*22) + .006*noise.noise(Vector(p)*70) - abs(p[0]-xc)
    for f in bm.faces:
        if cover(f.calc_center_median()) < 0: kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    for v in bm.verts:                               # pull the cut edge onto the smooth outline
        if v.is_boundary:
            for _ in range(5):
                c0, h = cover(v.co), .0006; gx = (cover(v.co + Vector((h, 0, 0))) - c0)/h; gz = (cover(v.co + Vector((0, 0, h))) - c0)/h; n2 = gx*gx + gz*gz + .05; s = max(-.004, min(.004, c0/n2)); v.co -= Vector((gx*s, 0, gz*s))
    bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True); bm.normal_update()
    for v in bm.verts: e = max(0, min(1, cover(v.co)/.012)); v.co += v.normal*(.0035 + .0045*e + .0022*noise.noise(v.co*16))
    me = bpy.data.meshes.new('tiger'); bm.to_mesh(me); bm.free(); me.shade_smooth(); ob = link(bpy.data.objects.new('tiger', me))
    col = ((.36, .145, .042), (.012, .009, .008), (.62, .50, .34)); a = me.attributes.new('coat', 'FLOAT_COLOR', 'POINT')
    co = np.array([v.co for v in me.vertices]); nr = np.array([v.normal for v in me.vertices]); a.data.foreach_set('color', np.array([(*np.mean([col[stripe(p, j)] for j in (-1.2, -.5, 0, .5, 1.2)], 0), 1) for p in co]).ravel())
    g = G('pelt'); g.principled({'Base Color': g.attr('coat', 'Color'), 'Roughness': .85}); me.materials.append(g.m)
    fur = [Hair(30+i) for i in range(3)]; tri = np.array([t.vertices[:] for t in (me.calc_loop_triangles() or me.loop_triangles)]); A = co[tri]; ar = np.linalg.norm(np.cross(A[:, 1]-A[:, 0], A[:, 2]-A[:, 0]), axis=1); pick = rng.choice(len(tri), 150000, p=ar/ar.sum()); uu = np.linspace(0, 1, 5)[:, None]
    for i in pick:
        w = rng.dirichlet((1, 1, 1)); p = w @ A[i]; n = w @ nr[tri[i]]; d = np.array([.15, 0, -1.]) + rng.normal(size=3)*.22; d -= n*(d @ n); L = rng.uniform(.007, .013)
        fur[stripe(p, rng.normal())].strand(p + d*L*uu + n*L*(.42*uu - .20*uu**2), .00008, .00001)
    for h, c in zip(fur, col): g = G('fur'); fr = g.n('BsdfHairPrincipled', {'Color': (min(1, c[0]*1.35), min(1, c[1]*1.35), min(1, c[2]*1.35)), 'Roughness': .4, 'Random Roughness': .2}, parametrization='COLOR'); h.build('fur', g.out(fr))
    return ob

def headmat():
    g = G('snakehead'); P = g.n('TexCoord').outputs['Object']; v = g.n('TexVoronoi', {'Vector': P, 'Scale': 210}, feature='DISTANCE_TO_EDGE').outputs[0]; d = g.ramp(v, 0, .18); z = g.n('SeparateXYZ', {0: P}).outputs[2]
    c = g.mix(g.ramp(z, -.004, .002), (.50, .42, .27), g.mix(g.noise(P, 60, 4), (.10, .065, .03), (.30, .20, .08))); c = g.mix(d, (.02, .015, .01), c)
    g.principled({'Base Color': c, 'Roughness': .3, 'Normal': g.bump(d, .6, .0010), 'Coat Weight': .5, 'Coat Roughness': .18}); return g.m

def brows_lashes(B, E, lash, H, hp, sf, lids, rng, soft, bw=1., ll=1.):
    # ---- brows and lashes
    fine = Hair(3)
    for s in (1, -1):
        ec, er = E[s]
        for _ in range(int(620*(.6+.4*bw))):
            t = rng.uniform(0, 1)**.9; x = ec[0] + s*er*(-1.35 + 3.05*t); arch = er*(1.52 + .62*math.sin(min(t/.68, 1)*math.pi/2) - 1.15*max(0, t-.62)**1.3*2)
            w = er*.30*(1 - .72*t)*min(1, .45+t*5); p = np.array([x, -.4, ec[2] + arch + rng.uniform(-1, 1)*w*bw]); q = sf.ray(hp(p), H.to_3x3() @ Vector((0, 1, 0)))
            if q is None: continue
            L = er*rng.uniform(.45, .85); up = .95*(1-t)**1.6 - .22*t; dr = np.array([s*(.35+t), -.10, up + rng.normal()*.12]); dr /= np.linalg.norm(dr); u = np.linspace(0, 1, 6)[:, None]
            fine.strand(sf.push(q + dr*L*u + np.array([0, -.0012, -.0012])*u**2, .0002 + .0007*u[:, 0]), .00006)
        for w, k, n, Ln, cv in ((1, 'up', 170, .0105, 1), (2, 'lo', 90, .0055, -1)):
            i = lash[('l' if s > 0 else 'r'), w]; q0 = B.co[i]; q = q0; Hi = np.array(H.inverted()); pq = B.lbs(i); q1 = (np.c_[pq, np.ones(len(pq))] @ Hi.T)[:, :3]; up = np.mean(q[:, 2]) > ec[2]; cvv = 1 if up else -1; n, Ln = ((190, .0098*ll) if up else (90, .005))
            dd = np.linalg.norm(q - ec, axis=1); kp = dd < np.percentile(dd, 45); q = q1[kp]; q = q[np.argsort(q[:, 0])]; dn = max(0, lids) if up else 0
            for _ in range(n):
                j = rng.integers(0, len(q)-1); p = q[j] + (q[j+1]-q[j])*rng.uniform(); out = p - ec; out /= np.linalg.norm(out); u = np.linspace(0, 1, 7)[:, None]; l = Ln*rng.uniform(.7, 1.1)
                fan = np.array([(p[0]-ec[0])/er*.5, 0, 0]); path = p + (out*[1, 1, .3] + fan + [0, -.25 - .5*dn, -.12*cvv - 1.1*dn])*l*u + np.array([0, 0, cvv*.75*l*(1 - .7*dn)])*u**2.0
                fine.strand(np.array([hp(a) for a in path]), .00007, .00001)
    fine.build('brows', soft)

def build(detail=3, throat=.85, tglow=0., snake=True, ganga=True, staff=True, lids=0., head=(4, 0, 0), neck=(2, 0, 0), gaze=(0, -1.6, -.02), hand=None):
    """Shiva, ready to light. throat 0..1 = how blue; hand = kwargs for Body.hand on his right side."""
    bpy.ops.wm.read_factory_settings(use_empty=True); rng = np.random.default_rng(7)
    B = Body(MORPH); B.rig()
    lips = np.clip(B.mask('mouth/mouth-upperlip-volume-incr', 'mouth/mouth-lowerlip-volume-incr')*1.5 - .12, 0, 1)
    warm = np.clip(B.mask('nose/nose-point-width-incr', 'ears/l-ear-wing-incr', 'ears/r-ear-wing-incr'), 0, 1)
    ev = np.array([v.co for v in B.eyes().data.vertices]); bpy.data.objects.remove(bpy.data.objects['eyes'])
    E = {}
    for s in (1, -1):
        q = ev[ev[:, 0]*s > 0]; lo, hi = q.min(0), q.max(0); r = (hi[2]-lo[2])/2; E[s] = (np.array([(lo[0]+hi[0])/2, hi[1]-r if False else lo[1]+r*1.03, (lo[2]+hi[2])/2]), r)
    EZ = float(E[1][0][2]); c0 = np.array([0, -.045, EZ + .02])
    # hairline: minimum elevation (deg) per azimuth, 0 = front, 180 = back
    hl = lambda az: np.interp(np.abs(az), [0, 25, 48, 68, 84, 105, 135, 180], [33, 33, 27, 17, 0, -14, -30, -38])
    d = B.co - c0; az = np.degrees(np.arctan2(d[:, 0], -d[:, 1])); el = np.degrees(np.arctan2(d[:, 2], np.hypot(d[:, 0], d[:, 1])))
    scalp = np.clip((el - hl(az))/5 + .3, 0, 1)*(np.linalg.norm(d, axis=1) < .2)
    lid = np.zeros(len(B.co)); lash = {}
    for s, k in ((1, 'l'), (-1, 'r')):
        for w in (1, 2):
            i = np.unique(np.concatenate([B.faces[f][0] for f in B.groups[f'helper-{k}-eyelashes-{w}']])); lash[k, w] = i
            for p in B.co[i]: lid = np.maximum(lid, np.exp(-(np.linalg.norm(B.co-p, axis=1)/.0022)**2))
    body = B.mesh('body', ['body'], attrs=dict(lips=lips, warm=warm, scalp=scalp, lidline=lid))
    body.data.materials.append(skin(EZ, throat, tglow))
    for f in ('head',): pass
    pose = {'upperarm01.L': (0, 32, 0), 'upperarm01.R': (0, -32, 0), 'neck01': neck, 'head': head}
    B.pose(pose); B.lids(lids); H = B.arm.pose.bones['head'].matrix @ B.arm.data.bones['head'].matrix_local.inverted(); hp = lambda p: np.array(H @ Vector(p))
    sf0 = Surface(body); tg = tiger(sf0, EZ, rng); sf = Surface(body, tg); m = body.modifiers.new('sub', 'SUBSURF'); m.levels = 1; m.render_levels = detail
    em = eyemat()
    for s in (1, -1): c, r = E[s]; eyeball(hp(c), r, hp(c)*[.93, 0, 1] + np.array(gaze), em)
    c0 = hp(c0); black = hairmat('jata', .93, .55, .34); soft = hairmat('brow', .97, .2, .3)
    brows_lashes(B, E, lash, H, hp, sf, lids, rng, soft)
    # ---- jata: locks swept over the skull into a tall coil
    top = np.array([0, .035, EZ + .128]); tip = hp(top); bd = tip - c0; bd /= np.linalg.norm(bd); jata = Hair(11)
    def dirv(a, e): a, e = math.radians(a), math.radians(e); return np.array([math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)])
    roots = [(a + rng.normal()*1.5, float(hl(a)) + 1.5 + rng.normal()*1.2) for a in np.linspace(-180, 176, 62)] + [(a + rng.normal()*3, min(80, float(hl(a)) + 19 + rng.normal()*3)) for a in np.linspace(-176, 172, 34)]
    for a, e in roots:
        d0 = dirv(a, e); P = []
        for t in np.linspace(0, 1, 26):
            dr = d0*(1-t) + bd*t; dr /= np.linalg.norm(dr); h = sf.ray(c0 + dr*.3, -dr); h = c0 + dr*.1 if h is None else h
            P.append(h + dr*(.0015 + .0135*math.sin(min(t*2.4, 1)*math.pi/2) + .012*t))
        P = smooth(np.array(P), 3); r0 = rng.uniform(.0052, .0082); r = r0*np.interp(np.linspace(0, 1, 26), [0, .12, .5, 1], [.45, .9, 1.05, .8]); jata.lock(P, r, 420, 7, .06, fly=.02)
    ax = bd*.8 + np.array([0, .10, .62]); ax /= np.linalg.norm(ax); s1 = np.cross(ax, [1., 0, 0]); s1 /= np.linalg.norm(s1); s2 = np.cross(ax, s1); base = tip - ax*.022
    for k in range(2):                               # the coil: two thick matted ropes
        n = 300; t = np.linspace(0, 1, n); an = 2*np.pi*(4.4*t + k/2); R = np.interp(t, [0, .18, .5, .8, 1], [.050, .057, .049, .034, .010]); hgt = .172*t
        jata.lock(base + ax*hgt[:, None] + s1*(R*np.cos(an))[:, None] + s2*(R*np.sin(an))[:, None], np.interp(t, [0, .75, 1], [.0128, .0105, .004]), 2600, 6, .035, fly=.012)
    core = np.linspace(-.02, .15, 12)[:, None]; tube('core', base + ax*core, np.interp(core[:, 0], [0, .1, .15], [.050, .036, .012]), mat=black)
    for t in np.linspace(0, 1, 14): jata.lock(base + ax*.006 + (s1*np.cos(6.283*t + np.linspace(0, 1.4, 40))[:, None] + s2*np.sin(6.283*t + np.linspace(0, 1.4, 40))[:, None])*.060, .0065, 260, 9, .05, fly=.01)
    for s in (1, -1):                                # long locks over shoulders and back
        for k in range(26):
            a = s*rng.uniform(98, 172); e = float(hl(a)) + rng.uniform(2, 22); d0 = dirv(a, e); h = sf.ray(c0 + d0*.3, -d0)
            if h is None: continue
            fr = k < 12; z0 = h[2]; xo = s*(rng.uniform(.085, .15) if fr else rng.uniform(.03, .16)); yo = (-.10 if fr else .10) + rng.normal()*.015; ln = rng.uniform(.24, .44)
            P = spline([h, h + d0*.022 + [0, 0, -.012], [xo*.8, h[1]+.012, z0 - .10], [xo, yo*.35, z0 - .185], [xo*1.02 + rng.normal()*.01, yo, z0 - .19 - ln*.45], [xo*.92 + rng.normal()*.018, yo*1.15, z0 - .19 - ln]], 70)
            r0 = rng.uniform(.0045, .0075); P = smooth(sf.push(P, r0*1.05), 4); P[3:] = sf.push(P[3:], r0*.95); jata.lock(P, r0*np.interp(np.linspace(0, 1, 70), [0, .1, .8, 1], [.6, 1, .8, .15]), 320, 7, .08, fly=.03)
    for _ in range(900):                             # loose hairs catching the rim light
        a, = rng.uniform(-180, 180, 1); d0 = dirv(a, float(hl(a)) + rng.uniform(0, 45)); h = sf.ray(c0 + d0*.3, -d0)
        if h is None: continue
        v = d0*.5 + rng.normal(size=3)*.35 + [0, .25, .25]; u = np.linspace(0, 1, 12)[:, None]; L = rng.uniform(.02, .06); jata.strand(h + d0*.008 + v*L*u + np.array([0, .3, -.6])*L*u**2 + rng.normal(size=3)*.006*np.sin(u*5), .00004)
    jata.build('jata', black)
    # ---- crescent moon in the coil
    a = np.linspace(-2.28, 2.28, 90); ro = .043; out = np.stack([np.cos(a), np.sin(a)], 1)*ro; ci = np.array([.0165, 0]); inn = np.stack([np.cos(a*.93), np.sin(a*.93)], 1)*.0355 - [0, 0]
    inn = np.stack([ci[0]-0 - .0355*np.cos(np.pi - 0*a) - .0355*0 + 0*a, 0*a], 1); th = np.abs(a)/2.28; mid = np.stack([np.cos(a), np.sin(a)], 1)*(ro - .021*(1-th**2.0))[:, None]; V, F = [], []
    for o2, i2, t2 in zip(out, mid, th):
        c = (o2+i2)/2; hw = .0085*(1-t2**2)+.0002; V += [(*o2, 0), (*c, hw), (*i2, 0), (*c, -hw)]
    F = [(4*i+j, 4*i+(j+1) % 4, 4*i+4+(j+1) % 4, 4*i+4+j) for i in range(89) for j in range(4)]
    g = G('moon'); nz = g.noise(g.n('TexCoord').outputs['Object'], 90, 6, .65); g.principled({'Base Color': g.mix(g.ramp(nz, .38, .62), (.20, .24, .33), (.70, .74, .82)), 'Roughness': .7, 'Emission Color': g.mix(g.ramp(nz, .35, .65), (.55, .72, 1.), (1., .97, .9)), 'Emission Strength': g.ramp(nz, .36, .66, .10, .85), 'Normal': g.bump(nz, .9, .004)})
    mo = meshob('moon', np.array(V)[:, [0, 2, 1]], F, g.m); mo.location = base + ax*.078 + np.array([.018, -.092, 0]); mo.rotation_euler = (0, math.radians(90-62), 0)
    mo.modifiers.new('s', 'SUBSURF').render_levels = 2; pl = link(bpy.data.objects.new('moonlight', bpy.data.lights.new('ml', 'POINT'))); pl.data.energy = .5; pl.data.color = (.6, .75, 1); pl.data.shadow_soft_size = .02; pl.location = mo.location + Vector((.01, -.05, 0))
    # ---- necklaces of rudraksha
    nk = np.array([0, .005, EZ - .175]); bm = bead_mesh(); g = G('rudraksha'); P0 = g.n('TexCoord').outputs['Object']; nn = g.noise(P0, 4, 6, .7); g.principled({'Base Color': g.mix(g.ramp(nn, .35, .7), (.045, .012, .006), (.27, .085, .032)), 'Roughness': .42, 'Normal': g.bump(g.noise(P0, 14, 5), .5, .05), 'Coat Weight': .25}); bm.materials.append(g.m)
    def drape(w, drop, gap, n=160, yb=.05):
        t = np.linspace(0, 2*np.pi, n, endpoint=False); front = (1+np.cos(t))/2; x = w*np.sin(t)*(1 - .25*front**3)
        P = np.stack([x, np.where(front > .5, -.16, yb), nk[2] + .02 - drop*front**1.5], 1); Q = []
        for p, f in zip(P, front):
            if f > .32: h = sf.ray([p[0], -.6, p[2]], [0, 1, 0]); Q.append(h + [0, -gap, 0] if h is not None else p)
            else: h = sf.ray([p[0], p[1], p[2]+.18], [0, 0, -1]); Q.append((h if h is not None else p) + [0, 0, gap])
        Q = np.array(Q); Q = np.vstack([Q, Q[:1]]); Q = smooth(sf.push(smooth(Q, 12), gap), 3); return Q
    beads('mala', drape(.082, .125, .0075), .0068, bm, 1); beads('mala', drape(.098, .215, .0095), .0088, bm, 2); beads('mala', drape(.112, .32, .0095), .0075, bm, 3)
    q = np.linspace(0, 2*np.pi, 90)[:, None]; beads('mala', base + ax*.030 + (s1*np.cos(q) + s2*np.sin(q))*.0725, .0062, bm, 5); beads('mala', base + ax*.092 + (s1*np.cos(q) + s2*np.sin(q))*.0615, .0052, bm, 6)
    if snake:
        # ---- Vasuki
        sh = nk[2]; ctrl = [[-.125, .02, sh-.02], [-.09, .075, sh+.045], [0, .098, sh+.075], [.085, .070, sh+.055], [.112, 0, sh+.012], [.075, -.075, sh-.015], [0, -.112, sh-.040], [-.078, -.085, sh-.012], [-.118, 0, sh+.022], [-.085, .085, sh+.072], [.02, .118, sh+.10], [.115, .085, sh+.072], [.162, .015, sh+.03]]
        P = spline(ctrl, 260); P = smooth(sf.push(P, .0165), 10); P = sf.push(P, .0150); rise = spline([P[-1], P[-1] + [.018, -.040, .018], P[-1] + [.026, -.060, .070], P[-1] + [.018, -.058, .125], P[-1] + [.006, -.075, .158], P[-1] + [-.004, -.112, .160]], 120); P = np.vstack([P, rise[1:]]); P = np.vstack([P[:250], smooth(P[250:], 6)]); n = len(P); t = np.arange(n)
        k = (t - 259)/119; ra = np.interp(t, [0, 40, 130, 259], [.004, .0125, .0165, .0150]); rb = ra.copy(); hd = k > 0
        ra[hd] = np.interp(k[hd], [0, .18, .36, .52, .66, .76, .82, .90, .96, 1], [.0150, .0165, .033, .041, .034, .0165, .0170, .0205, .0145, .0045]); rb[hd] = np.interp(k[hd], [0, .2, .4, .6, .76, .86, .95, 1], [.0150, .0125, .0085, .0080, .0110, .0140, .0105, .003])
        # keep the body round; the hood faces the viewer
        sn = snakemat(); tube('vasuki', P[:262], ra[:262], rb[:262], sn, 40); hood = tube('hood', P[256:], ra[256:], rb[256:], sn, 56, up=[0, 1, 1.])
        # sculpted head: broad jaw, tapered snout, brow ridge
        hc = P[-1] + np.array([0, .012, .002]); bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=1); hb = bpy.context.object; hb.name = 'snakehead'
        for v in hb.data.vertices:
            x, y, z = v.co; f = (1 - y)/2                      # f: 0 back of skull, 1 snout
            w = np.interp(f, [0, .35, .7, 1], [.85, 1.08, .78, .55]); hgt = np.interp(f, [0, .4, .75, 1], [.95, 1., .72, .5])
            brow = .16*math.exp(-((abs(x)-.62)/.2)**2 - ((y+.15)/.35)**2)*max(0, z); mouth = -.05*math.exp(-((z+.22)/.05)**2)*f
            v.co = ((x*(w+mouth))*.0205, y*.031, (z*hgt + brow)*.0135)
        hb.data.shade_smooth(); hb.location = hc; hb.rotation_euler = (math.radians(12), 0, math.radians(-10)); hb.data.materials.append(headmat())
        g = G('snakeeye'); g.principled({'Base Color': (.35, .12, .01), 'Roughness': .1, 'Coat Weight': 1., 'Emission Color': (1., .4, .05), 'Emission Strength': .25}); bpy.context.view_layer.update()
        for s in (1, -1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.0033, location=hb.matrix_world @ Vector((s*.0160, -.0085, .0050))); bpy.context.object.data.materials.append(g.m); bpy.context.object.data.shade_smooth()
    # ---- earrings
    gd = gold(); ear = np.where(B.mask('ears/l-ear-lobe-incr') > .75)[0]; le = B.co[ear].mean(0)
    for s in (1, -1):
        p = hp(le*[s, 1, 1]); q = np.linspace(0, 2*np.pi, 80); C = p + np.array([s*.004, 0, -.017]); tube('kundala', C + np.stack([.35*s*.017*np.sin(q)*0, .017*np.sin(q), .017*np.cos(q)], 1), .0026 + .0016*(1-np.cos(q))/2, mat=gd, seg=20); beads('drop', np.array([C + [0, 0, -.018], C + [0, 0, -.030]]), .0052, bm, 4)
    if staff:
        # ---- trishul
        tx, ty = -.215, .10; tz = EZ + .035; st = gold('trishul', (.86, .60, .28), .8, .17, .10, .6); tube('shaft', np.array([[tx, ty, z] for z in np.linspace(tz-.9, tz, 40)]), .0095, mat=st)
        for z, r in ((tz-.012, .016), (tz-.03, .0135), (tz, .0205), (tz+.012, .015)): q = np.linspace(-1, 1, 14); tube('ring', np.array([tx, ty, z]) + np.stack([0*q, 0*q, q*.006], 1), r*np.sqrt(np.maximum(1-q**2, 0.02)), mat=st)
        def blade(ctrl, w): P = spline(ctrl, 80) + [tx, ty, tz]; u = np.linspace(0, 1, 80); tube('blade', P, w*np.interp(u, [0, .50, .60, .70, 1], [.50, .42, .55, 1.45, .02]), w*np.interp(u, [0, .55, .7, 1], [.42, .36, .22, .02]), st, 24, up=[0, -1, 0])
        blade([[0, 0, 0], [0, 0, .09], [0, 0, .19], [0, 0, .27]], .0135)
        for s in (1, -1): blade([[0, 0, .012], [s*.034, 0, .008], [s*.056, 0, .046], [s*.052, 0, .105], [s*.066, 0, .185]], .0115)
        blk = gold('damaru', (.42, .13, .05), .5, .35, .25); q = np.linspace(-1, 1, 40); dc = np.array([tx+.004, ty-.030, tz-.125]); axd = np.array([.94, -.30, .16]); axd /= np.linalg.norm(axd)
        tube('damaru', dc + axd*(q*.036)[:, None], .011 + .017*np.abs(q)**1.3, mat=blk, seg=48); g = G('hide'); g.principled({'Base Color': (.62, .50, .34), 'Roughness': .6, 'Subsurface Weight': .2, 'Subsurface Scale': .004, 'Normal': g.bump(g.noise(g.n('TexCoord').outputs['Object'], 120, 5), .3, .001)})
        for s in (1, -1):
            e = np.linspace(0, 1, 12); tube('skinhead', dc + axd*s*(.036 + .0025*e)[:, None], .0285*np.sqrt(1.0001-e**2)+.0001, mat=g.m, seg=48); tube('rim', dc + axd*s*(.034 + .004*q[:, None]), .0283 + .0016*np.sqrt(1.0001-q**2), mat=st, seg=48)
        cord = Hair(9); v1 = np.cross(axd, [0, 0, 1.]); v1 /= np.linalg.norm(v1); v2 = np.cross(axd, v1)
        for i in range(20):
            a0 = i*2*np.pi/20; e = np.linspace(-1, 1, 14); cord.lock(dc + axd*(e*.034)[:, None] + (v1*math.cos(a0) + v2*math.sin(a0))*(.0125 + .0165*np.abs(e)[:, None]**1.2), .0007, 14, 40, .1)
        cord.lock(spline([[tx, ty-.014, tz-.055], [tx+.012, ty-.02, tz-.085], dc + [0, -.013, 0], [tx+.006, ty-.02, tz-.19], [tx+.014, ty-.024, tz-.26]], 50), .0022, 90, 20, .1); cord.build('cord', hairmat('cord', .3, .95, .5, (1, .35, .2)))
    if ganga:
        # ---- Ganga: springs from the coil and arcs down past his right side
        wat = Hair(21); g = G('ganga'); g.principled({'Base Color': (.70, .86, 1.), 'Roughness': .08, 'Specular IOR Level': 1., 'Transmission Weight': .55, 'IOR': 1.33, 'Emission Color': (.45, .75, 1.), 'Emission Strength': .22}); o0 = base + ax*.150 + np.array([-.006, -.012, 0])
        for _ in range(850):
            v = np.array([-.40, -.20, 1.04])*(1 + rng.normal()*.035) + rng.normal(size=3)*.028; T = rng.uniform(.28, .47); e = np.linspace(0, T, 34)[:, None]; wv = rng.normal(size=3)*.0016*np.sin(e*rng.uniform(20, 60) + rng.uniform(0, 6))
            wat.strand(o0 + rng.normal(size=3)*.0022 + v*e*.62 + np.array([0, 0, -4.1])*e**2*.62 + wv*(e/T), rng.uniform(.00012, .00042), .00005)
        wat.build('ganga', g.m); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); dm = bpy.context.object.data; bpy.data.objects.remove(bpy.context.object); dm.materials.append(g.m); dm.shade_smooth()
        for _ in range(420):
            e = rng.uniform(.12, .62); v = np.array([-.40, -.20, 1.04]) + rng.normal(size=3)*.075; o = link(bpy.data.objects.new('drop', dm)); o.location = o0 + v*e*.62 + np.array([0, 0, -4.1])*e*e*.62; o.scale = [rng.uniform(.0005, .0019)]*3
    if hand: B.hand('R', **hand); sf0 = Surface(body)
    # ---- rudraksha armbands
    for sd in ('L', 'R'):
        pb = B.arm.pose.bones['upperarm02.' + sd]; c = np.array(pb.head*.75 + pb.tail*.25); A = np.array((pb.tail - pb.head).normalized()); e1 = np.cross(A, [0, 1., 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(A, e1)
        for off, br in ((0, .0062), (.0135, .0062)):
            Q = []
            for an in np.linspace(0, 2*np.pi, 70, endpoint=False):
                dr = e1*math.cos(an) + e2*math.sin(an); h = sf0.ray(c + A*off + dr*.12, -dr); Q.append((c + A*off + dr*.05) if h is None else h + dr*br*.8)
            Q = np.array(Q + Q[:1]); beads('mala', smooth(Q, 4), br, bm, 8)
    return dict(B=B, sf=sf, hp=hp, base=base, ax=ax, EZ=EZ, face=hp([0, -.13, EZ]), head=c0, H=H)

def world(I, halo=True, flakes=True):
    s = bpy.context.scene; W = bpy.data.worlds.new('w'); s.world = W; g = G('w', W); bg = next(x for x in W.node_tree.nodes if x.type == 'BACKGROUND') if any(x.type == 'BACKGROUND' for x in W.node_tree.nodes) else g.n('Background')
    D = g.n('TexCoord').outputs['Generated']; z = g.n('SeparateXYZ', {0: D}).outputs[2]; M = g.math
    sky = g.mix(g.ramp(z, -.05, .45), (.030, .065, .135), (.002, .006, .022)); neb = g.ramp(g.noise(D, 3.2, 8, .6, .8), .5, .8); sky = g.mix(M('MULTIPLY', neb, .5), sky, (.05, .08, .17))
    star = g.n('TexVoronoi', {'Vector': D, 'Scale': 130}, feature='F1'); sp = M('MULTIPLY', g.ramp(star.outputs[0], .075, .02), g.ramp(g.n('SeparateColor', {0: star.outputs[1]}).outputs[0], .72, 1., 0, 9.)); sky = g.mix(1., sky, g.n('CombineColor', {0: sp, 1: sp, 2: sp}).outputs[0], 'ADD')
    g.put(bg.inputs[0], sky); bg.inputs[1].default_value = 1.
    o = next((x for x in W.node_tree.nodes if x.type == 'OUTPUT_WORLD'), None) or g.n('OutputWorld'); g.put(o.inputs[0], bg)
    # Kailash and the ranges around it
    nx, ny = 640, 260; X, Y = np.meshgrid(np.linspace(-8, 8, nx), np.linspace(6, 16, ny)); Zz = np.empty_like(X)
    for i in range(ny):
        for j in range(nx):
            p = Vector((X[i, j]*.62, Y[i, j]*.62, 3.3)); Zz[i, j] = noise.ridged_multi_fractal(p, 1.0, 2.1, 7, 1.0, 2.0)*.62
    rid = (Zz - Zz.min())/(np.ptp(Zz)); peak = np.maximum(0, 1 - np.hypot((X - .25)/2.5, (Y - 12)/3.0)); flank = np.exp(-((np.abs(X-.25)-4.2)/1.7)**2 - ((Y-13)/2.)**2)
    Z = I['EZ'] - 2.6 + 3.9*np.sin(np.minimum(peak*1.25, 1)*np.pi/2)**1.15*(.62 + .55*rid) + 1.9*flank*(.45 + rid) + .9*rid; Z += .018*np.sin(Z*13 + X*.6)*(peak > .08)
    F = [(i*nx+j, i*nx+j+1, (i+1)*nx+j+1, (i+1)*nx+j) for i in range(ny-1) for j in range(nx-1)]; g = G('snow'); n = g.n('SeparateXYZ', {0: g.n('NewGeometry').outputs['Normal']}).outputs[2]; P = g.n('NewGeometry').outputs['Position']
    k = g.ramp(g.math('ADD', n, g.math('MULTIPLY', g.noise(P, 5, 8, .7), .45)), .42, .60); g.principled({'Base Color': g.mix(k, (.06, .075, .11), (.72, .80, .92)), 'Roughness': .65, 'Normal': g.bump(g.noise(P, 14, 9, .7), .6, .08)})
    meshob('kailash', np.stack([X, Y, Z], -1).reshape(-1, 3), F, g.m)
    rng = np.random.default_rng(5); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); f = bpy.context.object; fm = f.data; fm.materials.append(glow('flake', (.75, .86, 1.), 1.1)); bpy.data.objects.remove(f)
    for _ in range(420 if flakes else 0): o = link(bpy.data.objects.new('flake', fm)); y = rng.uniform(-1.0, 1.6); x = rng.uniform(-.75, .75); zf = I['EZ'] + rng.uniform(-.7, .75); x += .4*np.sign(x) if y < .1 and abs(x) < .17 and zf < I['EZ'] + .3 else 0; o.location = (x, y, zf); o.scale = [rng.uniform(.0006, .0017)]*3
    f = I['face']; light('key', (-.95, -.80, f[2]+.50), f, 25, .28, (1., .78, .56)); light('fill', (1.1, -1.2, f[2]-.1), f, 2.0, 1.2, (.45, .62, 1.))
    light('rimR', (.70, .75, f[2]+.35), f, 34, .35, (.50, .70, 1.)); light('rimL', (-.75, .70, f[2]+.15), f, 20, .35, (.55, .74, 1.)); light('fire', (.15, -.75, f[2]-.75), (0, 0, f[2]-.15), 2.5, .4, (1., .42, .14))
    sun = link(bpy.data.objects.new('moonsun', bpy.data.lights.new('ms', 'SUN'))); sun.data.energy = 1.5; sun.data.color = (.62, .78, 1.); sun.rotation_euler = (math.radians(66), 0, math.radians(-72))
    if halo: aura(Vector(I['head']) + Vector((0, .24, .035)), .225, (.40, .62, 1.), 1.5, wire=.0006)

SHOTS = {'bust': ((-.10, -2.05, .03), (0, 0, -.045), 76, 9.0), 'face': ((-.10, -1.25, .0), (0, 0, .01), 85, 8.0)}
def shot(I, name):
    a, b, lens, fs = SHOTS[name]; f = Vector(I['face']); return camera(f*1 + Vector(a), Vector((0, f[1], f[2])) + Vector(b), lens, fs, tuple(f))
if __name__ == '__main__':
    out, w, spp, sh = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; I = build(3 if w > 700 else 2); world(I); shot(I, sh); render(out, w, w*16//9, spp, crop=eval(sys.argv[5]) if len(sys.argv) > 5 else None)
