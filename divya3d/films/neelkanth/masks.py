"""Sky / sea / solid masks for the ocean plates. python masks.py <outdir> C|D|E"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from ocean import *
out, s = sys.argv[1:3]; build_ocean(s == 'E'); a, b, l = CAMS[s]; c = camera(a, b, l, 16); c.data.dof.use_dof = False
for m in bpy.data.materials: g = G('', m); g.out(g.n('Emission', {'Color': (0, 0, 1) if m.name.startswith('sea') else (1, 0, 0), 'Strength': 1.}))
sc = bpy.context.scene; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Raw'
import kit; sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.view_settings.look = 'None'; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.filepath = f'{out}/{s}_mask.png'; bpy.ops.render.render(write_still=True)
