from pathlib import Path
import sys,ctypes
if sys.platform=='win32':ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
A=Path(__file__).resolve().parent
sys.path.insert(0,str(A))
import lab as b
import caustics as c
from lab import bpy
def go():
    ob=c.project(b.L,'Bench',[(1,(0,.01,.74),(0,0,0),1.),(31,(0,.01,.74),(.1,0,0),1.)],.36,150.,-.29)
    bpy.ops.mesh.primitive_plane_add(size=10)
    m=bpy.data.materials.new('A2_board')
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.027,.022,.012,1)
    m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.31
    bpy.context.object.data.materials.append(m)
    b.cam((.01,-.61,.533),(0,0,0),59)
    b.snap('prism',24,(624,351))
go()
