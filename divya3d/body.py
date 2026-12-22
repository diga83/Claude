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
