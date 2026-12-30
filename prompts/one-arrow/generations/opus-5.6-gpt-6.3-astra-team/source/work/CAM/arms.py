import bpy, sys; sys.path[:0]=['core','beats']; import B4, path
for n in ("cross1","cross2"):
    W,D,w=B4.man(n,0.)
    print("AR",n,w,{k:[round(v,2) for v in (W@D[k]).translation] for k in D if hasattr(D[k],'translation') and any(q in k.lower() for q in ("head","hand","fore","sword","arm","chest"))})
