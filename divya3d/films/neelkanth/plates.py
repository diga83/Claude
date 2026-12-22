"""Neelkanth: renders the layered plates. python plates.py <set> <outdir> <width> <samples>
sets: hero drink touch throat final still bg"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from parvati import *
which, out, w, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); D = 3 if w > 700 else 2; GR = (.10, 1., .50); sc = lambda: bpy.context.scene
def go(name, cam, **k):
    for o in [o for o in bpy.data.objects if o.type == 'CAMERA']: bpy.data.objects.remove(o)
    camera(*cam); render(f'{out}/{name}.png', w, w*16//9, spp, **k)
def dim(**k):
    for n, f in k.items(): bpy.data.objects[n].data.energy *= f
face = lambda f: ((-.10, f[1]-1.25, f[2]+.0), (0, f[1], f[2]-.015), 82, 8.)
bust = lambda f: ((-.10, f[1]-2.05, f[2]+.03), (0, f[1], f[2]-.045), 76, 9.)
if which == 'bg':
    I = dict(EZ=.8205, face=np.array([0, -.13, .82]), head=np.array([0, -.045, .84])); bpy.ops.wm.read_factory_settings(use_empty=True); world(I, halo=False, flakes=False); go('bg', bust(I['face']))
    for o in list(bpy.data.objects):
        if o.name == 'kailash': o.hide_render = True
    sc().render.film_transparent = True; o = aura(Vector((0, .24, .8205)), .225, (.40, .62, 1.), 1.6, wire=.0006); camera((0, -2.2, .8205), (0, .24, .8205), 50, 64); render(f'{out}/aura.png', w, w, 24)
if which == 'hero':
    I = build(D, throat=0., snake=False); world(I, flakes=False); backdrop_off(); f = I['face']; go('F', bust(f))
    dim(key=.45, rimL=.8); light('venom', (.12, f[1]-.45, f[2]-.42), f, 3.6, .25, GR); go('A', face(f))
if which == 'blink':
    I = build(D, throat=0., snake=False, lids=1.); world(I, flakes=False); backdrop_off(); f = I['face']; dim(key=.45, rimL=.8); light('venom', (.12, f[1]-.45, f[2]-.42), f, 3.6, .25, GR); go('A_shut', face(f), crop=(.2, .8, .42, .66))
if which == 'drink':
    I = build(D, throat=0., snake=False, ganga=False, staff=False, head=(-7, 0, 0), neck=(-3, 0, 0), lids=.22, gaze=(0, -1.6, -.24), hand=dict(wrist=(-.118, -.235, .650), fingers=(.94, .16, .16), palm=(-.10, .10, 1), curl=(12, 26, 24), thumb=6, elbow=(-.25, -.05, -1)))
    world(I, flakes=False); backdrop_off(); f = I['face']; B = I['B']; h = lambda n: np.array(B.arm.pose.bones[n+'.R'].head); c = (h('finger2-1') + h('finger5-1') + h('finger3-2'))/3 + np.array([-.012, 0, .022])
    g = G('halahala'); P = g.n('TexCoord').outputs['Object']; n = g.noise(P, 2.6, 6, .65, 1.8); g.principled({'Base Color': (.004, .02, .03), 'Roughness': .05, 'Coat Weight': 1., 'Emission Color': g.mix(n, (.0, .10, .16), (.05, .85, .42)), 'Emission Strength': g.ramp(n, .38, .66, .03, 1.9), 'Normal': g.bump(n, .6, .2)})
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=1, location=c); o = bpy.context.object; o.scale = (.036, .030, .015); o.data.shade_smooth(); o.data.materials.append(g.m)
    pl = link(bpy.data.objects.new('vl', bpy.data.lights.new('vl', 'POINT'))); pl.data.energy = .75; pl.data.color = GR; pl.data.shadow_soft_size = .025; pl.location = c + np.array([0, -.01, .045]); dim(key=.4, fill=.6)
    go('G', ((-.16, -1.62, f[2]-.02), (-.005, -.1, f[2]-.075), 76, 8.)); go('B', ((.10, -.95, c[2]+.13), (c[0]+.0, c[1], c[2]-.035), 92, 6., tuple(c)))
if which == 'touch':
    I = build(D, throat=.25, snake=False, ganga=False, staff=False, head=(5, 0, -9), neck=(1, 0, -3), lids=1.); f = I['face']; zT = I['EZ'] - .128
    place = ((.262, -.015, .0), -52); probe = Body(MORPH_P); ez = float(probe.co[np.unique(np.concatenate([probe.faces[k][0] for k in probe.groups['helper-l-eye']]))][:, 2].mean()); dz = I['EZ'] - .055 - ez; place = ((.262, -.015, dz), -52)
    from mathutils import Matrix; M = (Matrix.Translation(place[0]) @ Matrix.Rotation(math.radians(place[1]), 4, 'Z')).inverted(); R3 = M.to_3x3(); to = lambda p: tuple(M @ Vector(p)); dr = lambda v: tuple(R3 @ Vector(v))
    J = build_p(D, lids=.30, head=(6, 0, 0), neck=(3, 0, 0), gaze=(.0, -1., -.16), place=place, hand=dict(wrist=to((.112, -.128, zT-.060)), fingers=dr((-.95, .12, .30)), palm=dr((-.10, 1., .1)), curl=(14, 20, 14), thumb=10, elbow=dr((.15, -.25, -1))))
    world(I, flakes=False); backdrop_off(); light('pk', (-.35, -1.3, f[2]+.25), J['face'], 9, .4, (1., .80, .62)); go('H', ((.02, -2.0, f[2]-.02), (.095, -.08, f[2]-.055), 70, 11.))
if which == 'throat':
    I = build(D, throat=0., snake=False, ganga=False, staff=False, lids=1.); world(I, flakes=False); backdrop_off(); f = I['face']; cam = ((-.14, f[1]-1.15, f[2]-.16), (0, f[1], f[2]-.125), 88, 8.); go('I0', cam); b = bpy.data.objects['body']; b.data.materials.clear(); bpy.data.materials.remove(bpy.data.materials['shiva_skin']); b.data.materials.append(skin(I['EZ'], 1., 1.3)); go('I1', cam)
if which in ('final', 'still'):
    I = build(D, throat=1., tglow=.55, lids=0. if which == 'final' else 1.); world(I, flakes=False); backdrop_off(); go('J' if which == 'final' else 'K', bust(I['face']))
