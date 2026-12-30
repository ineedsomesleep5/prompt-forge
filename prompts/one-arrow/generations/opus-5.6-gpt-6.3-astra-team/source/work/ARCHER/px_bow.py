import sys; sys.path.insert(0, 'core'); sys.path.insert(0, 'work/ARCHER'); from common import *
reset(); import bdraw; c = bdraw.bow_proxy(97); c.name = 'BOW'
for o in list(c.objects):
    if 'shaft' in o.name or 'head' in o.name: bpy.data.objects.remove(o)
publish('BOW')
