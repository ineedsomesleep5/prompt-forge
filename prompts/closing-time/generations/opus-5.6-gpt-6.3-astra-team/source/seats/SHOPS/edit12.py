p = r"{{FOLDER}}/seats/SHOPS/lib.py"; t = open(p, encoding="utf8").read()
a = 't.image = bpy.data.images.load(f"{TEX}/{img}_names.png" if "names=1" in sys.argv and os.path.exists(f"{TEX}/{img}_names.png") else f"{TEX}/{img}.png", check_existing=True); col = t.outputs[0]'
assert t.count(a) == 1
t = t.replace(a, 't.image = bpy.data.images.load(f"{TEX}/{img}_names.png" if "names=0" not in sys.argv and os.path.exists(f"{TEX}/{img}_names.png") else f"{TEX}/{img}.png", check_existing=True); t.image.name = f"{img}.png"; col = t.outputs[0]  # the invented names are the default; the image keeps the plain name because CAMERA\'s texture limits go by name')
open(p, "w", encoding="utf8").write(t)
