"""Samudra Manthan: Mandara churning the ocean, Vasuki as the rope, devas and asuras pulling."""
from shiva import *

def puller(name, skinc, cloth, metal, seed):
    """One posed, dressed figure as a single mesh list, hands on the rope at z = 1.02 m above the feet."""
    before = set(bpy.data.objects); B = Body({**{k: v for k, v in MORPH.items() if 'eye' not in k}}); B.rig(); zf = B.co[:13000, 2].min()
    g = G(name+'_skin'); n = g.noise(g.n('TexCoord').outputs['Object'], 30, 4); g.principled({'Base Color': g.mix(n, tuple(.75*c for c in skinc), skinc), 'Roughness': .42, 'Subsurface Weight': .15, 'Subsurface Scale': .01})
    b = B.mesh('b', ['body']); b.data.materials.append(g.m); g = G(name+'_cloth'); g.principled({'Base Color': cloth, 'Roughness': .6, 'Sheen Weight': .5}); sk = B.mesh('s', ['helper-skirt']); sk.data.materials.append(g.m)
    B.pose({'spine03': (12, 0, 0), 'neck01': (-10, 0, 0), 'upperleg01.L': (-34, 0, 0), 'lowerleg01.L': (30, 0, 0), 'upperleg01.R': (12, 0, 0), 'lowerleg01.R': (22, 0, 0)}); z = zf + 1.02
    for s, y in (('R', -.36), ('L', -.56)): B.hand(s, wrist=(-.05 if s == 'R' else .05, y, z + .03), fingers=(.55 if s == 'R' else -.55, -.6, -.5), palm=(.5 if s == 'R' else -.5, 0, -.8), curl=(45, 60, 40), thumb=30, elbow=(-.5 if s == 'R' else .5, .2, -.5))
    H = B.arm.pose.bones['head'].matrix; gd = metal; top = np.array(B.arm.pose.bones['head'].tail); t = np.linspace(0, 1, 40); q = np.array(H.to_3x3() @ B.arm.data.bones['head'].matrix_local.to_3x3().inverted() @ Vector((0, .05, 1))); q /= np.linalg.norm(q)
    tube('c', top - q*.075 + q*(.27*t[:, None]) + [0, .012, 0], np.interp(t, [0, .06, .10, .3, .34, .40, .62, .68, .9, .96, 1], [.094, .104, .094, .088, .10, .080, .062, .070, .030, .036, .002]), mat=gd, seg=32)
    ax = np.array(B.arm.pose.bones['neck01'].tail); a = np.linspace(0, 6.283, 50); sf = Surface(b); C = sf.push(ax + np.stack([.11*np.sin(a), -.09*np.cos(a), -.10 - .07*np.cos(a)], 1), .008); tube('n', C, .008, mat=gd, seg=12)
    hr = Hair(seed); 
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in set(bpy.data.objects) - before:
        if o.type == 'MESH' and len(o.data.polygons): me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.shade_smooth(); out.append(me)
    for o in set(bpy.data.objects) - before: bpy.data.objects.remove(o)
    return out, zf

def build_ocean(poison=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); rng = np.random.default_rng(3); W = bpy.data.worlds.new('w'); bpy.context.scene.world = W; g = G('w', W); D = g.n('TexCoord').outputs['Generated']; z = g.n('SeparateXYZ', {0: D}).outputs[2]
    hor, zen = ((.03, .16, .10), (.004, .012, .014)) if poison else ((.62, .27, .10), (.022, .045, .10)); cl = g.noise(g.n('Mapping', {0: D, 3: (1, 1, 3.2)}).outputs[0], 3.1, 9, .62, .7); sky = g.mix(g.ramp(z, 0, .42), hor, zen); sky = g.mix(g.math('MULTIPLY', g.ramp(cl, .42, .72), .75), sky, (.05, .09, .075) if poison else (.17, .10, .085))
    bg = g.n('Background', {0: sky, 1: 1.}); o = next((x for x in W.node_tree.nodes if x.type == 'OUTPUT_WORLD'), None) or g.n('OutputWorld'); g.put(o.inputs[0], bg)
    # sea
    bpy.ops.mesh.primitive_plane_add(size=1); sea = bpy.context.object; m = sea.modifiers.new('o', 'OCEAN'); m.geometry_mode = 'GENERATE'; m.repeat_x = m.repeat_y = 3; m.resolution = m.viewport_resolution = 14; m.spatial_size = 34; m.wave_scale = 1.15; m.choppiness = 1.35; m.wind_velocity = 13; m.random_seed = 4; m.time = 3.1; sea.location = (-34, -34, 0)
    g = G('sea'); P = g.n('NewGeometry').outputs['Position']; X = g.n('SeparateXYZ', {0: P}).outputs; r = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', X[0], X[0]), g.math('MULTIPLY', X[1], X[1]))); fo = g.noise(P, 1.1, 10, .72, .5); near = g.ramp(r, 6.5, 2.9); foam = g.ramp(g.math('ADD', fo, g.math('ADD', g.math('MULTIPLY', near, .26), g.math('MULTIPLY', X[2], .16))), .66, .80)
    g.principled({'Base Color': g.mix(foam, (.004, .024, .028) if poison else (.006, .030, .045), (.70, .75, .74)), 'Roughness': g.ramp(foam, 0, 1, .09, .7), 'Normal': g.bump(g.noise(P, 5.5, 8, .65), .35, .10), 'IOR': 1.33, 'Emission Color': (.03, 1., .42), 'Emission Strength': g.math('MULTIPLY', g.ramp(r, 9., 2.2), g.math('MULTIPLY', g.ramp(fo, .40, .72), 1.1 if poison else 0.))}); sea.data.materials.append(g.m)
    # Mandara
    na, nh = 520, 420; A, T = np.meshgrid(np.linspace(0, 2*np.pi, na, endpoint=False), np.linspace(0, 1, nh)); V = []
    for a, t in zip(A.ravel(), T.ravel()):
        z = -1.5 + 13.5*t; R = np.interp(t, [0, .12, .35, .6, .85, 1], [3.1, 2.55, 2.15, 1.75, .95, .05]); p = Vector((math.cos(a)*2, math.sin(a)*2, z*.42)); k = 1 + .09*noise.ridged_multi_fractal(p*2.3, 1., 2.1, 5, 1., 2.) - .12 + .42*(noise.ridged_multi_fractal(p*.62, 1., 2.1, 6, 1., 2.)*.5 - .55) + .10*noise.noise(p*3.1); waist = math.exp(-((z-2.7)/1.5)**2)*.6; R = R*(k*(1-waist) + .93*waist); V.append((R*math.cos(a), R*math.sin(a), z))
    F_ = [(i*na+j, i*na+(j+1) % na, (i+1)*na+(j+1) % na, (i+1)*na+j) for i in range(nh-1) for j in range(na)]; g = G('rock'); P = g.n('NewGeometry').outputs['Position']; nz = g.n('SeparateXYZ', {0: g.n('NewGeometry').outputs['Normal']}).outputs[2]; nn = g.noise(P, 2.2, 9, .68); gr = g.ramp(g.math('ADD', nz, g.math('MULTIPLY', nn, .7)), .72, 1.02)
    g.principled({'Base Color': g.mix(gr, g.mix(g.ramp(nn, .35, .65), (.055, .040, .032), (.20, .145, .10)), (.045, .085, .025)), 'Roughness': .85, 'Normal': g.bump(nn, .8, .16)}); meshob('mandara', V, F_, g.m); w = G('wetrock'); w.principled({'Base Color': w.mix(w.noise(w.n('NewGeometry').outputs['Position'], 3, 8, .7), (.012, .011, .011), (.075, .060, .050)), 'Roughness': .28, 'Normal': w.bump(w.noise(w.n('NewGeometry').outputs['Position'], 5, 9, .7), .9, .12)})
    # Vasuki: three turns, then out to both sides
    rr = .21; t = np.linspace(0, 1, 420); an = np.pi/2 + 2*np.pi*(3.0*t) + np.pi; h = 1.55 + 2.2*t; core = np.stack([(2.28 - .10*t + rr)*np.cos(an), (2.28 - .10*t + rr)*np.sin(an), h], 1)
    zr = 1.18; L = spline([[-15, -2.9, zr], [-9, -2.75, zr], [-4.6, -2.62, zr+.05], [-1.8, -2.56, 1.5], core[0]], 200); Rr = spline([core[-1], [1.8, -2.56, 3.2], [4.6, -2.62, 1.6], [8.0, -2.75, zr], [14.5, -2.9, zr]], 200); P = smooth(np.vstack([L[:-1], core, Rr[1:]]), 14)
    sm = snakemat(); tr = sm.node_tree
    for n in tr.nodes:                                                          # scales sized for a giant
        if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 210) < 1e-3: n.inputs[1].default_value = 17.
        if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 95) < 1e-3: n.inputs[1].default_value = 5.
        if n.type == 'BUMP': n.inputs['Distance'].default_value = .02
    tube('vasuki', P, rr, mat=sm, seg=40)
    D_, zf = puller('deva', (.62, .36, .20), (.80, .46, .08), gold('dg', (.95, .62, .24), .12, .2, .1), 1); As, _ = puller('asura', (.17, .085, .065), (.24, .02, .03), gold('ag', (.40, .22, .14), .12, .35, .1), 2)
    for sd, M in ((-1, D_), (1, As)):
        for i in range(9):
            x = sd*(4.1 + 1.02*i + rng.normal()*.07); j = np.argmin(np.where((P[:, 0]*sd > 3.2), abs(P[:, 0]-x), 99)); top = P[j]; side = -1 if i % 2 else 1; e = link(bpy.data.objects.new('p', None)); e.location = (x, top[1] + side*.0, top[2] - 1.02 - zf + .02); e.rotation_euler = (math.radians(-9), 0, math.radians(90*sd*1. + rng.normal()*5)); e.scale = [1.0 + rng.normal()*.035]*3
            for me in M: o = link(bpy.data.objects.new('fig', me)); o.parent = e
            r = Vector((x, top[1], .06)); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=.85, location=r); q = bpy.context.object
            for v in q.data.vertices: v.co = v.co*(1 + .35*noise.noise(v.co*2.2 + Vector((i*3, sd, 0))) + .16*noise.noise(v.co*6.5 + Vector((i, 0, 0)))); v.co.z *= .30
            q.data.shade_smooth(); q.data.materials.append(w.m)
    if poison: light('venom', (0, -4.6, .5), (0, -1, 5), 850, 2., (.08, 1., .38)); light('back', (6, 14, 11), (0, 0, 4), 1700, 5, (.22, .55, .60)); light('kf', (-9, -13, 9), (0, 0, 3), 420, 5, (.35, .6, .75))
    else: light('sun', (-15, 11, 7.5), (0, -1, 3), 9000, 3., (1., .58, .26)); light('fl', (8, -16, 9), (0, 0, 3), 1900, 9, (.40, .58, .95)); light('kf', (-9, -12, 5), (0, -2, 2), 1500, 4, (1., .70, .42))

CAMS = {'C': ((-4.2, -17.5, 3.6), (0, 0, 4.7), 22), 'D': ((-9.8, -6.3, 2.35), (-3.4, -1.9, 2.25), 27), 'E': ((1.6, -13.5, 1.5), (0, 0, 4.9), 24)}
if __name__ == '__main__':
    out, w, spp, sh = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; build_ocean(sh == 'E'); a, b, l = CAMS[sh]; c = camera(a, b, l, 16); c.data.dof.use_dof = False; render(out, w, w*16//9, spp)
