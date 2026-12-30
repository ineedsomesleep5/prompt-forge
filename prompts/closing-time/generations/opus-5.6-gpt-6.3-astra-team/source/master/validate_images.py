"""Verify unpacked pixel data as well as packed bytes. A truncated image can pass pack_all."""
import bpy
def inventory():
    bad=[];checked={}
    for im in bpy.data.images:
        if not im.users or im.source in {'VIEWER','GENERATED'}:continue
        if im.source not in {'FILE','MOVIE','SEQUENCE','TILED'}:continue
        loaded=im.has_data
        try:
            pf=im.packed_file
            if not pf or pf.size<=0:raise ValueError('no packed bytes')
            w,h=im.size[:]
            if not w or not h or not im.has_data:raise ValueError('failed to decode dimensions')
            px=im.pixels
            if len(px)<w*h or len(px)==0:raise ValueError('incomplete raster')
            first,last=px[0],px[-1]
            checked[im.name]=dict(w=w,h=h,bytes=pf.size)
        except Exception as exc:
            bad.append(dict(name=im.name,reason=str(exc),source=im.filepath))
        finally:
            # Free cached decode data between sources. Keep initially resident or edited buffers.
            if not loaded and im.has_data and not im.is_dirty and im.packed_file:im.buffers_free()
    return checked,bad
