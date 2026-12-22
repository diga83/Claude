"""Divya 3D kit: shader helpers, strand hair, ropes, beads, metal, aura, lights, camera."""
import bpy, math, numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
link = lambda o: (bpy.context.collection.objects.link(o), o)[1]

# ---------- shader graph helper ----------
class G:
    def __init__(s, name, target=None):
        s.m = target or bpy.data.materials.new(name)
        if s.m.node_tree is None: s.m.use_nodes = True
        s.t = s.m.node_tree
    def n(s, kind, ins=None, **props):
        x = s.t.nodes.new('ShaderNode' + kind)
        for k, v in props.items(): setattr(x, k, v)
        for k, v in (ins or {}).items(): s.put(x.inputs[k], v)
        return x
    def put(s, sock, v):
        if hasattr(v, 'outputs'): v = v.outputs[0]
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        else:
            if sock.type == 'RGBA' and len(v) == 3: v = (*v, 1)
            sock.default_value = v
    def math(s, op, a, b=0., c=0., clamp=False): return s.n('Math', {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]
    def ramp(s, v, lo, hi, a=0., b=1.):
        return s.n('MapRange', {'Value': v, 'From Min': lo, 'From Max': hi, 'To Min': a, 'To Max': b}, interpolation_type='SMOOTHSTEP').outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.n('Mix', data_type='RGBA', blend_type=mode); x.clamp_factor = True
        s.put(x.inputs[0], f); s.put(x.inputs[6], a); s.put(x.inputs[7], b); return x.outputs[2]
    def attr(s, name, out='Fac'): return s.n('Attribute', attribute_name=name).outputs[out]
    def noise(s, vec, scale, detail=4, rough=.55, dist=0.):
        return s.n('TexNoise', {'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist}).outputs[0]
    def bump(s, h, strength=.3, dist=.001, normal=None):
        i = {'Height': h, 'Strength': strength, 'Distance': dist}
        if normal: i['Normal'] = normal
        return s.n('Bump', i).outputs[0]
    def out(s, shader, vol=None):
        o = next((x for x in s.t.nodes if x.type == 'OUTPUT_MATERIAL'), None) or s.n('OutputMaterial')
        s.put(o.inputs['Surface'], shader); return s.m
    def principled(s, ins):
        x = next((q for q in s.t.nodes if q.type == 'BSDF_PRINCIPLED'), None) or s.n('BsdfPrincipled')
        for k, v in ins.items(): s.put(x.inputs[k], v)
        return x

def glow(name, color, power):
    g = G(name); return g.out(g.n('Emission', {'Color': color, 'Strength': power}))

def gold(name='gold', tint=(.83, .50, .16), scale=1., rough=.24, relief=.45, patina=.22):
    """Antique temple gold: engraved vine relief, dark patina in the recesses, fine scratches."""
    g = G(name); p = g.n('TexCoord').outputs['Object']
    v = g.n('TexVoronoi', {'Vector': p, 'Scale': 210 * scale}, feature='SMOOTH_F1').outputs[0]
    w = g.noise(p, 90 * scale, 3, .5, 2.); h = g.math('ADD', v, g.math('MULTIPLY', w, .8))
    pat = g.ramp(h, .45, .85)
    g.principled({'Base Color': g.mix(pat, (tint[0]*patina, tint[1]*patina*.85, tint[2]*patina*.9), tint), 'Metallic': 1.,
        'Roughness': g.ramp(g.noise(p, 400*scale), .3, .7, rough*.7, rough*1.7), 'Normal': g.bump(h, relief, .0012)})
    return g.m

# ---------- geometry ----------
def frames(P):
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    n = np.cross(T[0], [0, 0, 1.]); n = n if np.linalg.norm(n) > .1 else np.cross(T[0], [1., 0, 0]); N = [n/np.linalg.norm(n)]
    for t in T[1:]:
        n = N[-1] - t*np.dot(N[-1], t); N.append(n/np.linalg.norm(n))
    N = np.array(N); return T, N, np.cross(T, N)

def spline(pts, n):
    """Smooth path through control points."""
    p = np.array(pts, float); p = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); m = len(p) - 3
    u = np.linspace(0, m - 1e-9, n); i = u.astype(int); t = (u - i)[:, None]
    a, b, c, d = p[i], p[i+1], p[i+2], p[i+3]
    q = .5*((2*b) + (c-a)*t + (2*a-5*b+4*c-d)*t**2 + (3*b-a-3*c+d)*t**3)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; s = np.linspace(0, L[-1], n)
    return np.stack([np.interp(s, L, q[:, k]) for k in range(3)], 1)

def meshob(name, V, F, mat=None, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(), [], F)
    if uv is not None:
        li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
        me.uv_layers.new(name='uv').data.foreach_set('uv', np.asarray(uv)[li].ravel())
    me.shade_smooth()
    if mat: me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))

def tube(name, P, ra, rb=None, mat=None, seg=32, up=None):
    """Sweep an ellipse (ra sideways, rb up) along path P. uv = (around, metres along)."""
    P = np.asarray(P, float); n = len(P); T, N, B = frames(P)
    if up is not None:
        B = np.asarray(up, float) - T*(T @ np.asarray(up, float))[:, None]; B /= np.linalg.norm(B, axis=1, keepdims=True); N = np.cross(B, T)
    ra = np.broadcast_to(ra, n); rb = ra if rb is None else np.broadcast_to(rb, n)
    a = np.linspace(0, 2*np.pi, seg + 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    V = P[:, None] + N[:, None]*(np.cos(a)[None, :, None]*ra[:, None, None]) + B[:, None]*(np.sin(a)[None, :, None]*rb[:, None, None])
    uv = np.stack(np.broadcast_arrays(a[None]/(2*np.pi), L[:, None]), -1); k = seg + 1
    F = [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(n-1) for j in range(seg)]
    return meshob(name, V.reshape(-1, 3), F, mat, uv.reshape(-1, 2))

class Hair:
    """Collects strands, then becomes one Cycles hair object."""
    def __init__(s, seed=1): s.c, s.r, s.rng = [], [], np.random.default_rng(seed)
    def strand(s, P, r0, r1=None): s.c.append(P); s.r.append(np.linspace(r0, r0*.35 if r1 is None else r1, len(P)))
    def lock(s, P, rad, n=140, twist=9., frizz=.12, thick=.00011, fly=.05):
        """A matted lock: n strands wound around path P; rad = radius per point (m)."""
        P = np.asarray(P, float); m = len(P); T, N, B = frames(P); rad = np.broadcast_to(rad, m)
        L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); t = np.linspace(0, 1, m); g = s.rng
        lump = 1 + .16*np.sin(t*L*160 + g.uniform(0, 6)) + .1*np.sin(t*L*71 + g.uniform(0, 6))
        for _ in range(n):
            q = math.sqrt(g.uniform(.08, 1)); a = g.uniform(0, 6.283) + twist*L*6.283*t*(1 + .15*g.normal())
            wob = sum(g.normal()*np.sin(t*L*f + g.uniform(0, 6)) for f in (60, 130, 260))*frizz
            r = rad*lump*np.clip(q + wob, 0, 1.25)
            if g.uniform() < fly: r = r + rad*g.uniform(.3, 1.3)*np.abs(np.sin(t*math.pi*g.integers(1, 5)))
            s.strand(P + N*(np.cos(a)*r)[:, None] + B*(np.sin(a)*r)[:, None], thick*g.uniform(.7, 1.3))
    def build(s, name, mat):
        h = bpy.data.hair_curves.new(name); h.add_curves([len(c) for c in s.c])
        h.points.foreach_set('position', np.concatenate(s.c).astype(np.float32).ravel())
        a = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT')
        a.data.foreach_set('value', np.concatenate(s.r).astype(np.float32)); h.materials.append(mat)
        print(name, len(s.c), 'strands'); return link(bpy.data.objects.new(name, h))

def hairmat(name, melanin=.85, red=.35, rough=.3, tint=(1, 1, 1)):
    g = G(name); return g.out(g.n('BsdfHairPrincipled', {'Melanin': melanin, 'Melanin Redness': red, 'Tint': tint,
        'Roughness': rough, 'Radial Roughness': .45, 'Random Color': .35, 'Random Roughness': .2}, parametrization='MELANIN'))

class Surface:
    """The posed body as a collision surface."""
    def __init__(s, *obs):
        s.v, s.f = np.zeros((0, 3)), []
        for ob in obs: s.add(ob)
        if s.f: s.bvh = BVHTree.FromPolygons(s.v.tolist(), s.f)
    def add(s, ob):
        dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg); me = e.to_mesh()
        n = len(s.v); s.v = np.vstack([s.v, [e.matrix_world @ v.co for v in me.vertices]]); s.f += [tuple(i+n for i in p.vertices) for p in me.polygons]; e.to_mesh_clear()
    def only(s, keep):
        """The same surface without faces whose first vertex fails keep(i)."""
        q = Surface(); q.v = s.v; q.f = [f for f in s.f if keep(f[0])]; q.bvh = BVHTree.FromPolygons(q.v.tolist(), q.f); return q
    def ray(s, o, d):
        h = s.bvh.ray_cast(Vector(o), Vector(d).normalized()); return None if h[0] is None else np.array(h[0])
    def push(s, P, gap):
        """Move points out so they rest `gap` above the skin."""
        P = np.array(P, float); gap = np.broadcast_to(gap, len(P))
        for i, p in enumerate(P):
            c, n, _, d = s.bvh.find_nearest(Vector(p))
            side = (Vector(p) - c).dot(n)
            if side < gap[i]: P[i] = np.array(c + n*gap[i])
        return P

def smooth(P, k=3, keep=True):
    P = P.copy()
    for _ in range(k): P[1:-1] = (P[:-2] + 2*P[1:-1] + P[2:])/4
    return P

def bead_mesh(kind='rudraksha'):
    """Rudraksha seed: five deep grooves, knobbly thorns."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1); o = bpy.context.object; me = o.data
    for v in me.vertices:
        c = v.co.normalized(); a = math.atan2(c.y, c.x); groove = abs(math.sin(a*2.5))**.35
        k = 1 - .22*(1-groove) + .20*abs(noise.noise(c*5.5))+ .10*noise.noise(c*13); k *= 1 - .18*max(0, abs(c.z)-.85)/.15
        v.co = c*k
    me.shade_smooth(); bpy.data.objects.remove(o); return me

def beads(name, P, r, me, seed=0, spacing=1.92):
    P = np.asarray(P); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, int(L[-1]/(r*spacing))); rng = np.random.default_rng(seed)
    Q = np.stack([np.interp(np.linspace(0, L[-1], n), L, P[:, k]) for k in range(3)], 1); T = np.gradient(Q, axis=0)
    for q, t in zip(Q, T):
        o = link(bpy.data.objects.new(name, me)); o.location = q; o.scale = [r*rng.uniform(.93, 1.05)]*3
        e = Vector(t).to_track_quat('Z', 'Y'); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = e @ Vector((0, 0, 1)).rotation_difference(Vector((0, 0, 1))) @ __import__('mathutils').Quaternion((0, 0, 1), rng.uniform(0, 6))

def aura(center, R, color, power, name='aura', wire=.0009):
    """Prabha: a filigree mandala of light, facing -y. One object, so it can be spun."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = wire; cu.bevel_resolution = 1
    def add(P, w=1.):
        s = cu.splines.new('POLY'); s.points.add(len(P)-1); s.points.foreach_set('co', np.c_[P[:, 0], P[:, 1]*0, P[:, 1], np.ones(len(P))].ravel()); s.points.foreach_set('radius', np.full(len(P), w))
    a = np.linspace(0, 2*np.pi, 721)
    pol = lambda r, th: np.stack([r*np.cos(th), r*np.sin(th)], 1)
    for r, w in ((.70, 1.3), (.72, .6), (.86, .8), (.98, 1.6), (1.0, .6)): add(pol(R*r*np.ones_like(a), a), w)
    add(pol(R*(.79 + .055*np.cos(a*24)), a), .8); add(pol(R*(.79 - .055*np.cos(a*24)), a), .8)
    add(pol(R*(.92 + .045*np.sin(a*36)), a), .6); add(pol(R*(.92 - .045*np.sin(a*36)), a), .6)
    u = np.linspace(-1, 1, 41)
    for i in range(32):
        c = i*2*np.pi/32; big = i % 2 == 0; h = .24 if big else .13; wd = np.pi/32*(1.05 if big else .7)
        for k, w in ((1., 1.1), (.62, .6)):
            r = 1.01 + h*k*(1-np.abs(u)**1.6); add(pol(R*r, c + wd*k*np.sign(u)*(1-(1-np.abs(u))**1.7)*np.cos(u*1.2)), w)
        s = np.linspace(0, 1, 24); add(pol(R*(1.03 + (h+.10)*s), np.full(24, c)), .5)
    o = link(bpy.data.objects.new(name, cu)); o.location = center; cu.materials.append(glow(name, color, power)); return o

def garment(name, sf, cover, mat, lift=.005, cuts=1, fold=.0, zone=None):
    """Cloth cut from the body surface wherever cover(p) > 0 (metres inside the hem). Attribute 'hem' = that distance."""
    import bmesh
    C = sf.v[np.array([f[:3] for f in sf.f])].mean(1); bm = bmesh.new(); V = {}
    for f, c in zip(sf.f, C):
        if cover(c) > -.03 and (zone is None or zone(c)):
            for i in f:
                if i not in V: V[i] = bm.verts.new(sf.v[i])
            try: bm.faces.new([V[i] for i in f])
            except ValueError: pass
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    for _ in range(4): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if cover(f.calc_center_median()) < 0], context='FACES'); bm.normal_update()
    for v in bm.verts:
        if v.is_boundary:
            for _ in range(5):
                c0, h = cover(v.co), .0006; gr = Vector([(cover(v.co + Vector(e)*h) - c0)/h for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]); v.co -= gr*max(-.004, min(.004, c0/(gr.length_squared + .05)))
    hem = [cover(v.co) for v in bm.verts]
    for v in bm.verts: v.co += v.normal*(lift + fold*noise.noise(Vector((v.co[0]*30, v.co[1]*30, v.co[2]*7))))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.attributes.new('hem', 'FLOAT', 'POINT').data.foreach_set('value', hem); me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me)); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .0016; m.offset = 1; return o

def silk(name, base, zari=(.85, .55, .18), hem=.014, scale=1.):
    """Handwoven silk: thread weave, gold buta motifs, solid zari border at the hem."""
    g = G(name); P = g.n('TexCoord').outputs['Object']; X = g.n('SeparateXYZ', {0: P}).outputs; M = g.math
    wv = M('MULTIPLY', M('SINE', M('MULTIPLY', M('ADD', X[0], X[1]), 5200.)), M('SINE', M('MULTIPLY', X[2], 5200.)))
    v = g.n('TexVoronoi', {'Vector': P, 'Scale': 62*scale, 'Randomness': .0}, feature='F1').outputs[0]; pet = g.ramp(v, .20, .15); ring = M('MULTIPLY', g.ramp(v, .27, .29), g.ramp(v, .34, .32)); bt = M('MAXIMUM', pet, M('MULTIPLY', ring, .8))
    h = g.attr('hem'); bd = g.ramp(h, hem, hem-.0008); ln = M('MULTIPLY', g.ramp(M('ABSOLUTE', M('SUBTRACT', h, hem+.004)), .0012, .0006), 1.); lat = g.ramp(M('SINE', M('MULTIPLY', M('ADD', X[0], M('ADD', X[1], X[2])), 900.)), -.4, .2, .45, 1.)
    gd = M('MAXIMUM', M('MAXIMUM', M('MULTIPLY', bd, lat), ln), bt)
    g.principled({'Base Color': g.mix(gd, g.mix(g.noise(P, 30, 3), tuple(c*.75 for c in base), base), zari), 'Metallic': M('MULTIPLY', gd, .9), 'Roughness': g.ramp(gd, 0, 1, .42, .28), 'Normal': g.bump(M('ADD', M('MULTIPLY', wv, .35), M('MULTIPLY', gd, 1.)), .3, .0006), 'Sheen Weight': .5, 'Sheen Tint': base, 'Sheen Roughness': .35}); return g.m

# ---------- camera, light, render ----------
def aim(o, tgt): o.rotation_euler = (Vector(tgt) - o.location).to_track_quat('-Z', 'Y').to_euler()
def light(name, loc, tgt, power, size, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, 'AREA'); d.energy, d.size, d.color = power, size, color
    o = link(bpy.data.objects.new(name, d)); o.location = loc; aim(o, tgt); return o
def camera(loc, tgt, lens=85, fstop=2.8, focus=None):
    c = bpy.data.cameras.new('cam'); o = link(bpy.data.objects.new('cam', c)); o.location = loc; aim(o, tgt); c.lens = lens
    c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = (Vector(focus or tgt) - Vector(loc)).length
    bpy.context.scene.camera = o; return o
def backdrop_off():
    """Render the figure alone, on transparency."""
    bpy.context.scene.render.film_transparent = True
    for o in bpy.data.objects:
        if o.name.split('.')[0] in ('kailash', 'flake', 'aura'): o.hide_render = True
def render(path, w=1080, h=1920, spp=128, exposure=0., crop=None):
    import time; s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles
    c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 8; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 5
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = exposure
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = 100; s.render.use_persistent_data = True
    if crop: s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = crop
    s.render.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); print('RENDER', round(time.time()-t, 1), 's')
