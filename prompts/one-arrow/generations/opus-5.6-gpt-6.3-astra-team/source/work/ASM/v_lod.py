import sys; sys.path.insert(0, 'core'); from common import *
reset()
for n, x in ((300000, 0), (60000, 1.6), (8000, 3.2)): c = append_collection(f"work/ASM/lod_{n}.blend", "OUT"); [setattr(o, "location", (x, 0, 0)) for o in c.objects]
night_studio((1.6, 0, 1), 2, neutral=True); camera((1.0, -6.5, 1.3), (1.0, 0, 1), 45); setup_render(w=1500, h=700, spp=24); render("stills/ASM/lod.png")
