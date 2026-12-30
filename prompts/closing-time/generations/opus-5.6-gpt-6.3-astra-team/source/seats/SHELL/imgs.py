import bpy
t=0
for i in sorted(bpy.data.images,key=lambda i:-i.size[0]*i.size[1]):
    if not i.users: continue
    b=i.size[0]*i.size[1]*4*(2 if i.is_float else 1)/1e6; t+=b; print("IMG",i.name,tuple(i.size),"float" if i.is_float else "",round(b),"MB")
print("IMG total",round(t));
