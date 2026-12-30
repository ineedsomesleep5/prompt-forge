import sys; sys.path.insert(0, 'core'); from common import *
import film
S = film.build([40], None, {}, ['B1'], []); s = S.scene; s.frame_set(40)
m = bpy.data.materials['ARCHER_breath']; nt = m.node_tree; em = next(n for n in nt.nodes if n.type == 'EMISSION'); mx = next(n for n in nt.nodes if n.type == 'MIX_SHADER')
al = mx.inputs[0].links[0].from_node      # al = clamp(den*pv * 11/n)
def up(n, i): return n.inputs[i].links[0].from_node
dp = up(al, 0); den = up(dp, 0); bf = up(den, 0); wd = up(den, 1); wdd = up(wd, 0); body, front, wisp, dil, lip = up(bf, 0), up(bf, 1), up(wdd, 0), up(wdd, 1), up(wd, 1)
s.render.engine = 'CYCLES'; s.cycles.samples = 6; s.cycles.use_denoising = False; s.render.resolution_x, s.render.resolution_y = 640, 360; s.render.resolution_percentage = 50; s.render.use_motion_blur = False; s.use_nodes = False if hasattr(s, 'use_nodes') else None; s.render.image_settings.file_format = 'PNG'
ob = bpy.data.objects['ARCHER_breath']; print('DBG2', ob.visible_camera, ob.hide_render, s.cycles.transparent_max_bounces, [n.outputs[0].default_value for n in nt.nodes if n.type == 'VALUE'], al.operation, dp.operation, den.operation, body.type, front.type, wisp.type, dil.type, lip.type)
for l in list(mx.inputs[0].links): nt.links.remove(l)
mx.inputs[0].default_value = .45
for l in list(em.inputs[0].links): nt.links.remove(l)
em.inputs[0].default_value = (0, 1, 0, 1)
for nm, n in (('body', body), ('front', front), ('wisp', wisp), ('dil', dil), ('lip', lip), ('den', den)):
    nt.links.new(n.outputs[0], em.inputs[1]); s.render.filepath = os.path.abspath(f'work/ARCHER/dbg_{nm}.png'); bpy.ops.render.render(write_still=True)
