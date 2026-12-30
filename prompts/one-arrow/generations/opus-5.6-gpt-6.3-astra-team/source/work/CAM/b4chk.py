import sys; sys.path[:0]=['core']; import film; from common import *
S=film.build([324,361],None,{},["B4","ARROW"],[]); n=sorted(o.name for o in bpy.data.objects if o.name.startswith("CAM_"))
print("CHK file",film.FILE["B4"],"| volumes",[o.name for o in bpy.data.objects if o.type=="VOLUME"],"| X gone",not any("POWDER_X" in k for k in n),"| CAM objects",len(n),"| warnings",[w for w in film.WARNINGS if "B4" in str(w)][:4])
