"""Test master: SHELL + LIGHT + TABLE + FOOD through power.apply. work/test.blend"""
import sys; sys.path.insert(0,r"{{FOLDER}}/common")
import ct,bpy,os
s=ct.reset(); sh='shell.blend' if os.path.exists(ct.out('SHELL','shell.blend')) and 'grey' not in sys.argv else 'grey.blend'
for seat,f,c in (('SHELL',sh,'SHELL' if sh=='shell.blend' else 'GREY'),('LIGHT','light.blend','LIGHT'),('TABLE','table.blend','TABLE'),('TABLE','food.blend','FOOD'),('DECAY','decay.blend','DECAY')):
    try: ct.append(ct.out(seat,f),c); print('got',c)
    except Exception as e: print('MISSING',c,e)
if sh=='shell.blend':     # zones that the shell does not have yet come from the greybox
    try:
        c=ct.append(ct.out('SHELL','grey.blend'),'GREY'); have={x.name.split('.')[1] for x in bpy.data.collections['SHELL'].children_recursive if '.' in x.name and len(x.all_objects)}; print('shell zones',have,[ (x.name,len(x.all_objects)) for x in bpy.data.collections['SHELL'].children])
        for z in list(c.children):
            if z.name.split('.')[-1] in have: [bpy.data.objects.remove(o) for o in list(z.all_objects)]
    except Exception as e: print(e)
for o in list(bpy.data.objects):
    if any(k in o.name.lower() for k in ('grey_table','grey_counter','grey_palm','grey_menu','grey_chair','grey_food_table','grey_cup','grey_pend','grey_store','grey_neon')) and o.type=='MESH': print('drop',o.name); bpy.data.objects.remove(o)
import power; ct.film_camera(s); print(power.apply(s)); bpy.ops.wm.save_as_mainfile(filepath=ct.ROOT+'/seats/TABLE/work/test.blend')
