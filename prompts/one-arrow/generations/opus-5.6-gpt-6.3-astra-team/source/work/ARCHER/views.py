import sys; sys.path.insert(0, 'core'); from common import *
import numpy as np
V_ = {"front": ((3.2, -.1, 1.5), (.2, .1, 1.45), 50), "right": ((.3, -3.6, 1.5), (.3, 0, 1.45), 50), "top": ((.3, 0, 5), (.3, .001, 1), 50), "back": ((-2.2, -1.6, 1.8), (.2, 0, 1.45), 50),
      "b1L": ((1.08, .045, 1.505), (.4, .07, 1.545), 50), "b1C": ((1.08, -.01, 1.50), (.4, .06, 1.545), 50), "b1R": ((1.06, -.075, 1.505), (.4, .055, 1.54), 50), "cu": ((.62, -.62, 1.62), (.04, .06, 1.56), 60)}
def go(tag, names=None, w=640, h=480):
    s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; sh = s.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_shadows = True; s.display.render_aa = '8'
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.view_settings.view_transform = 'Standard'; out = []
    for m in bpy.data.materials:
        if m.use_nodes and m.node_tree:
            b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None); nm = m.name.lower()
            col = (.75, .72, .65) if any(x in nm for x in ('hair', 'cord', 'lace', 'bone')) else (.45, .35, .15) if 'gold' in nm else (.35, .06, .04) if any(x in nm for x in ('lacq', 'mask_b', 'skin')) else None
            if b and not b.inputs[0].is_linked and col is None: col = tuple(b.inputs[0].default_value)[:3]
            if col: m.diffuse_color = (*[max(.04, x) for x in col], 1)
            elif m.diffuse_color[0] > .75: m.diffuse_color = (.3, .28, .27, 1)
    for n in names or V_:
        l, t, f = V_[n]; o = camera(l, t, f, name='V_' + n); render(f'stills/ARCHER/_{tag}_{n}.png'); out.append(P(f'stills/ARCHER/_{tag}_{n}.png'))
    return out
if __name__ == "__main__":
    a = args(); bpy.ops.wm.open_mainfile(filepath=P(a[0])); go(a[1], a[2].split(',') if len(a) > 2 else None)
