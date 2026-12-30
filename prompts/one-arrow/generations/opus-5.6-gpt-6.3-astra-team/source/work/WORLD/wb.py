"""form check without the GPU slot, workbench like POSE's wfilm.py: q.py cpu -- --python work/WORLD/wb.py -- out.png"""
import sys; sys.path.insert(0, "core"); from common import *
reset(); s = bpy.context.scene; x = 0
for nm, X, Y in (("big0", 0, 0), ("foot0", -1.35, -.4), ("foot2", 1.25, -.5), ("tall0", 1.3, .6)): c = append_collection("publish/CLODS_HERO.blend", "CLE_" + nm); [setattr(o, "location", (X, Y, 0)) for o in c.objects]
s.render.engine = 'BLENDER_WORKBENCH'; sh = s.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (.8, .8, .8); sh.show_cavity = True; sh.show_shadows = True; s.display.render_aa = '8'
s.render.resolution_x, s.render.resolution_y = 1500, 850; camera((0, -2.9, 1.1), (0, 0, .48), 28); render("stills/WORLD/wb_erupt.png")
