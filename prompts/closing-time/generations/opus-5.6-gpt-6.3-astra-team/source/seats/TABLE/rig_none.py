import bpy
def view_cam(v):
    from mathutils import Vector
    P={'final':((51.72,-1.185,5.709),(51.42,-1.203,5.634),29,.205,2.8),'steam':((52.15,-1.16,5.76),(51.5,-1.2,5.70),36,.66,2.8),'counter':((61.5,-7.0,6.4),(61.5,-12,6.3),28,5,5.6),'palm':((43.0,1.2,6.2),(45.6,2.9,7.2),28,3,4),'room':((43.2,-9.5,8.6),(56,2,5.6),24,9,8)}[v]; cd=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',cd); bpy.context.scene.collection.objects.link(o); o.location=P[0]; o.rotation_euler=(Vector(P[0])-Vector(P[1])).to_track_quat('Z','Y').to_euler(); cd.lens=P[2]; cd.dof.use_dof=True; cd.dof.focus_distance=P[3]; cd.dof.aperture_fstop=P[4]; cd.clip_start=.01; return o
