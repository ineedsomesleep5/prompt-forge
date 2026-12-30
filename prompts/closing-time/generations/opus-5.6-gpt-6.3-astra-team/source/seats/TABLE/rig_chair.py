from mathutils import Vector
def view_cam(v):
    P={'all':((1.6,-2.6,1.15),(.62,.4,.55),35,2.9,5.6),'close':((1.05,.35,1.02),(.62,.95,1.02),24,.62,3.4),'under':((.2,-1.0,.62),(0,0,.45),40,1.0,5.6)}[v]; cd=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',cd); bpy.context.scene.collection.objects.link(o); o.location=P[0]; o.rotation_euler=(Vector(P[1])-Vector(P[0])).to_track_quat('-Z','Y').to_euler(); cd.lens=P[2]; cd.dof.use_dof=True; cd.dof.focus_distance=P[3]; cd.dof.aperture_fstop=P[4]; return o
bpy.context.scene.view_settings.view_transform='AgX'; bpy.context.scene.view_settings.exposure=-.3; bpy.context.scene.world=bpy.data.worlds.new('w')
