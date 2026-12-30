import re, sys
p = "core/film.py"; t = open(p, encoding="utf-8").read()
old = "import hashlib, shutil; src = {l: bpy.path.abspath(l.filepath) for l in keep};"
assert t.count(old) == 1
new = "import hashlib, shutil; src = {l: _libfile(l) for l in keep};"
t = t.replace(old, new)
head = "def save_scene(S, name):"
assert t.count(head) == 1
t = t.replace(head, '''def _libfile(l):
    """Real file of a linked library. One that is linked from inside another library keeps a path relative to THAT file."""
    c = [bpy.path.abspath(l.filepath)] + ([os.path.join(os.path.dirname(_libfile(l.parent)), l.filepath.lstrip("/\\\\"))] if l.parent and l.filepath.startswith("//") else []) + [P("publish", os.path.basename(l.filepath.replace("\\\\", "/")))]
    f = next((os.path.normpath(q) for q in c if os.path.isfile(q)), None)
    if not f: raise FileNotFoundError(f"library {l.name}: {l.filepath}")
    return f
''' + head)
t2 = t.replace('more = sorted({(bpy.path.abspath("//" + r, library=l), r) for l, r in carry})', 'more = sorted({(os.path.join(os.path.dirname(src.get(l) or _libfile(l)), r), r) for l, r in carry})')
assert t2 != t; t = t2
compile(t, p, "exec"); open("work/ASM/film_new.py", "w", encoding="utf-8", newline="\n").write(t)
raw = open(p, encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in raw else "\n"
o2 = 'os.path.exists(bpy.path.abspath(i.filepath, library=i.library))      # picture'
assert t.count(o2) == 1
t = t.replace(o2, 'os.path.exists(os.path.join(os.path.dirname(_libfile(i.library)), i.filepath[2:]) if i.library else bpy.path.abspath(i.filepath))      # picture')
compile(t, p, "exec"); open("work/ASM/film_new.py", "w", encoding="utf-8", newline=nl).write(t)
