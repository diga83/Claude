"""Human base for Divya 3D: loads MakeHuman's CC0 mesh, sculpts it with morph targets, rigs, poses."""
import bpy, json, os, numpy as np
from mathutils import Matrix, Vector
MH = os.environ.get('MAKEHUMAN_DATA', '/home/user/makehumancommunity/makehuman/makehuman/data')

def to_bl(v):  # MakeHuman is decimetres, y-up; Blender metres, z-up, facing -y
    v = np.asarray(v, float); return np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1) * 0.1

def read_obj(path):
    vs, uv, faces, groups, g = [], [], [], {}, None
    for l in open(path):
        p = l.split()
        if not p: continue
        if p[0] == 'v': vs.append([float(x) for x in p[1:4]])
        elif p[0] == 'vt': uv.append([float(x) for x in p[1:3]])
        elif p[0] in 'go': g = p[1]
        elif p[0] == 'f':
            groups.setdefault(g, []).append(len(faces))
            c = [q.split('/') for q in p[1:]]
            faces.append(([int(q[0]) - 1 for q in c], [int(q[1]) - 1 if len(q) > 1 and q[1] else 0 for q in c]))
    return np.array(vs), np.array(uv), faces, groups

def read_target(name):
    idx, d = [], []
    for l in open(f'{MH}/targets/{name}.target'):
        if l[0] == '#' or not l.strip(): continue
        p = l.split(); idx.append(int(p[0])); d.append([float(x) for x in p[1:4]])
    return np.array(idx, int), np.array(d).reshape(-1, 3)

class Body:
    def __init__(self, morphs):
        """morphs: {target path: weight}; '~' in a name expands to both l- and r- sides."""
        self.v, self.uv, self.faces, self.groups = read_obj(f'{MH}/3dobjs/base.obj')
        for k, w in morphs.items():
            for n in ([k.replace('~', 'l-'), k.replace('~', 'r-')] if '~' in k else [k]):
                i, d = read_target(n); self.v[i] += d * w
        self.co = to_bl(self.v)
        self.skel = json.load(open(f'{MH}/rigs/default.mhskel'))
        self.weights = json.load(open(f'{MH}/rigs/default_weights.mhw'))['weights']
        self.arm = None

    def mask(self, *targets):
        """0..1 per-vertex mask from where morph targets act (lips, brows, ...)."""
        m = np.zeros(len(self.v))
        for t in targets:
            i, d = read_target(t); a = np.linalg.norm(d, axis=1); m[i] = np.maximum(m[i], a / a.max())
        return m

    def rig(self):
        arm = bpy.data.armatures.new('rig'); o = self.arm = bpy.data.objects.new('rig', arm)
        bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode='EDIT')
        J = {k: Vector(self.co[i].mean(0)) for k, i in self.skel['joints'].items()}
        for n, b in self.skel['bones'].items():
            e = arm.edit_bones.new(n); e.head, e.tail = J[b['head']], J[b['tail']]
            if (e.tail - e.head).length < 1e-4: e.tail = e.head + Vector((0, 0, .005))
        for n, b in self.skel['bones'].items():
            if b['parent']: arm.edit_bones[n].parent = arm.edit_bones[b['parent']]
        bpy.ops.object.mode_set(mode='OBJECT'); return o

    def pose(self, rot):
        """{bone: (x, y, z) degrees} about world axes through the bone head; parents first."""
        for n, (x, y, z) in rot.items():
            bpy.context.view_layer.update()
            pb = self.arm.pose.bones[n]; M = pb.matrix.copy(); h = Matrix.Translation(M.translation)
            R = Matrix.Rotation(np.radians(z), 4, 'Z') @ Matrix.Rotation(np.radians(y), 4, 'Y') @ Matrix.Rotation(np.radians(x), 4, 'X')
            pb.matrix = h @ R @ h.inverted() @ M
        bpy.context.view_layer.update()

    def bind(self, ob, vidx):
        """Skin an object whose vertex i follows base vertex vidx[i]."""
        inv = {}
        for i, j in enumerate(vidx): inv.setdefault(int(j), []).append(i)
        for b, ws in self.weights.items():
            g = None
            for j, w in ws:
                if j in inv and w > 0:
                    g = g or ob.vertex_groups.new(name=b); g.add(inv[j], w, 'REPLACE')
        m = ob.modifiers.new('rig', 'ARMATURE'); m.object = self.arm

    def mesh(self, name, groups, bind=True, attrs=None):
        fs = [self.faces[f] for g in groups for f in self.groups[g]]
        used = np.unique(np.concatenate([f[0] for f in fs])); re = {int(u): i for i, u in enumerate(used)}
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.co[used].tolist(), [], [[re[i] for i in f[0]] for f in fs])
        uvl = me.uv_layers.new(name='uv')
        uvl.data.foreach_set('uv', self.uv[np.concatenate([f[1] for f in fs])].ravel())
        a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', self.co[used].ravel())
        for k, m in (attrs or {}).items():
            a = me.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', m[used])
        me.shade_smooth(); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
        if bind and self.arm: self.bind(ob, used)
        return ob

    def eyes(self):
        """High-poly eyes fitted to the sculpted face."""
        d = f'{MH}/eyes/high-poly/high-poly'; _, uv, faces, _ = read_obj(d + '.obj')
        sc, rows, on = np.ones(3), [], False
        for l in open(d + '.mhclo'):
            p = l.split()
            if on and len(p) == 9: rows.append([float(x) for x in p])
            elif p and p[0] in ('x_scale', 'y_scale', 'z_scale'):
                k = 'xyz'.index(p[0][0]); sc[k] = abs(self.v[int(p[1])][k] - self.v[int(p[2])][k]) / float(p[3])
            elif p and p[0] == 'verts': on = True
        r = np.array(rows); idx = r[:, :3].astype(int)
        v = (self.v[idx] * r[:, 3:6, None]).sum(1) + r[:, 6:] * sc
        me = bpy.data.meshes.new('eyes'); me.from_pydata(to_bl(v).tolist(), [], [f[0] for f in faces])
        me.uv_layers.new(name='uv').data.foreach_set('uv', uv[np.concatenate([f[1] for f in faces])].ravel())
        me.shade_smooth(); ob = bpy.data.objects.new('eyes', me); bpy.context.collection.objects.link(ob)
        if self.arm: self.bind(ob, idx[:, 0])
        return ob

    # ---- acting helpers
    def lbs(self, idx):
        """Posed positions of base vertices idx (linear blend skinning)."""
        idx = np.asarray(idx); P = np.c_[self.co[idx], np.ones(len(idx))]; out = np.zeros((len(idx), 3)); W = np.zeros(len(idx)); at = {int(j): i for i, j in enumerate(idx)}
        for b, ws in self.weights.items():
            h = [(at[j], w) for j, w in ws if j in at]
            if not h: continue
            M = np.array(self.arm.pose.bones[b].matrix @ self.arm.data.bones[b].matrix_local.inverted()); i = np.array([a for a, _ in h]); w = np.array([c for _, c in h])
            out[i] += (P[i] @ M.T)[:, :3]*w[:, None]; W[i] += w
        return out/np.maximum(W, 1e-6)[:, None]

    def bend(self, bone, axis, deg):
        """Rotate a bone about an axis given in the rest pose; the parent's motion carries it."""
        M = self.arm.data.bones[bone].matrix_local.to_3x3(); R = Matrix.Rotation(np.radians(deg), 3, Vector(axis).normalized())
        pb = self.arm.pose.bones[bone]; pb.matrix_basis = pb.matrix_basis @ (M.inverted() @ R @ M).to_4x4()

    def lids(self, k):
        """k: 0 open .. 1 closed (negative = wider)."""
        for s in 'LR':
            self.bend(f'orbicularis03.{s}', (1, 0, 0), 33*k); self.bend(f'orbicularis04.{s}', (1, 0, 0), -7*k)
        bpy.context.view_layer.update()

    def hand(self, side, wrist, fingers, palm, curl=(20, 25, 20), thumb=15, spread=0, elbow=(0, .3, -1)):
        """Reach: put the wrist at a point, fingers along `fingers`, palm facing `palm` (world vectors)."""
        A, PB = self.arm.data.bones, self.arm.pose.bones; h0 = lambda n: np.array(A[f'{n}.{side}'].head_local); w0 = h0('wrist')
        f0 = h0('finger3-1') - w0; f0 /= np.linalg.norm(f0); acr = h0('finger2-1') - h0('finger5-1'); n0 = np.cross(f0, acr); n0 /= np.linalg.norm(n0)
        if n0 @ (h0('finger1-3') - h0('finger2-1')) < 0: n0 = -n0                 # the thumb sits on the palm side
        fr = lambda f, n: (lambda f, n: np.stack([f, n, np.cross(f, n)], 1))(*(lambda f, n: (f, (n - f*(n @ f))/np.linalg.norm(n - f*(n @ f))))(np.array(f, float)/np.linalg.norm(f), np.array(n, float)))
        R = Matrix((fr(fingers, palm) @ fr(f0, n0).T).tolist()); emp = lambda n: (bpy.context.collection.objects.link(o := bpy.data.objects.new(n, None)), o)[1]
        for n in ('upperarm02', 'lowerarm02'): b = PB[f'{n}.{side}']; b.lock_ik_x = b.lock_ik_y = b.lock_ik_z = True
        t = emp('ik'); t.location = wrist; p = emp('pole'); sh = PB[f'upperarm01.{side}'].head; p.location = Vector(sh) + Vector(elbow)
        c = PB[f'lowerarm02.{side}'].constraints.new('IK'); c.target = t; c.chain_count = 4; c.use_stretch = False; c.iterations = 500
        best = None
        for a in range(-180, 180, 30):                                             # find the roll that points the elbow at the pole
            c.pole_target = p; c.pole_subtarget = ''; c.pole_angle = np.radians(a); bpy.context.view_layer.update()
            el = PB[f'lowerarm01.{side}'].head; e = (Vector(el) - p.location).length + 4*(PB[f'lowerarm02.{side}'].tail - t.location).length
            if best is None or e < best[0]: best = (e, a)
        c.pole_angle = np.radians(best[1]); q = emp('rot'); q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = (R @ A[f'wrist.{side}'].matrix_local.to_3x3()).to_quaternion()
        k = PB[f'wrist.{side}'].constraints.new('COPY_ROTATION'); k.target = q
        ax = np.cross(f0, n0)
        for fi in range(2, 6):
            for j in range(3): self.bend(f'finger{fi}-{j+1}.{side}', ax, curl[j]*(1 + .08*(fi-3)))
            self.bend(f'finger{fi}-1.{side}', n0, spread*(fi-3.5))
        for j in (2, 3): self.bend(f'finger1-{j}.{side}', ax, thumb)
        bpy.context.view_layer.update(); print('hand', side, 'err', round((PB[f'lowerarm02.{side}'].tail - t.location).length, 4))
