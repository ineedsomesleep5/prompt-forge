"""Section-local texture limits and deduplication. Only affects explicitly requested builds.
The master stays full-resolution. Never sample or re-encode animated or data-atlas steam.
"""
import bpy,hashlib,re,math
from contextlib import contextmanager
from collections import defaultdict
def images():
    maps=defaultdict(list)
    trees=set(bpy.data.node_groups)
    for obj in [*bpy.data.materials,*bpy.data.worlds,*bpy.data.lights]:
        if obj.node_tree:trees.add(obj.node_tree)
    for tree in trees:
        for node in tree.nodes:
            if node.type in ('TEX_IMAGE','TEX_ENVIRONMENT') and node.image:
                maps[node.image].append(node)
    return maps
def key(im):
    if im.source!='FILE' or not im.packed_file or im.is_dirty or getattr(im,'animation_data',None):return
    return (im.colorspace_settings.name,im.alpha_mode,getattr(im,'use_half_precision',False),im.packed_file.size,
            hashlib.sha256(im.packed_file.data).hexdigest())
def deduplicate():
    # Byte identity and decode settings both have to agree. Leave the original ID in
    # the master if anything outside shader nodes still references it.
    by={};changes={}
    for im,nodes in sorted(images().items(),key=lambda x:x[0].name):
        sig=key(im)
        if not sig:continue
        if sig in by:
            first=by[sig]
            for node in nodes:node.image=first
            changes[im.name]=first.name
        else:by[sig]=im
    return changes
def cap(im,k):
    name=re.sub(r'\.\d{3}$','',im.name)
    if im.source!='FILE' or not im.packed_file or getattr(im,'animation_data',None):return
    if k in 'EFGH':
        if name.startswith(('plastic_broom_','WetFloorSign_','ladder_sectioned_','cardboard_box_','wheelchair_','trashbag_','round_spectacles_')):return 256
        if name.startswith(('covers.png','vhs.png','directory','MACHINES_CLOCK_','MACHINES_SCREENS_')):return 512
        if name=='tracks.png' and k in 'GH':return 128
        if name.startswith('banner') and k in 'GH':return 512
        if name in {'small.png','posters.png'} and k=='E':return 768
        if name.startswith('fab_'):return 256
    if k in 'AB':
        # The dial occupies the foreground through the bank strike on both sides.
        if name.startswith('MACHINES_CLOCK_') or name=='ground.exr':return None
        if name.startswith(('wheelchair_','cardboard_box_','ladder_sectioned_','trashbag_','WetFloorSign_')):return 512
        if name.startswith(('cup_col_1k','cup_ink_1k','MACHINES_SCREENS_','mural','arrow','menu','booth')):return 512
        if name in {'covers.png','vhs.png','small.png','fab_floral.png','fab_plaid.png','fab_hounds.png'}:return 512 if k=='B' else 256
        if k=='A' and name.startswith(('directory','banner','ven','posters','signs')):return 512
        if name.startswith('banner'):return 1024
    if k in 'CD':
        # Keep the record sleeves, TV atlas, publicity and floor at full density.
        if name in {'covers.png','vhs.png','posters.png','floorwear.png','ground.exr','terrazzo.png'}:return None
        if name.startswith('round_spectacles_'):return 128
        if name.startswith(('ladder_sectioned_','trashbag_','wheelchair_')):return 256
        if name.startswith(('plastic_broom_','cardboard_box_','wheelchair_','WetFloorSign_','banner','directory','round_spectacles_','ladder_sectioned_','trashbag_')):return 512
        if name in {'arrow.png','booth.png','dust_food.png','acoustic.png','mural.png','menus.jpg','vend1.png','vend2.png','exit.png','carpet.png'}:return 512
        if name in {'cup_col_1k.png','cup_ink_1k.png'}:return 256
        if k=='D' and name in {'fab_floral.png','fab_hounds.png','fab_plaid.png'}:return None
    if name=='cup_col.png' or (name=='cup_ink.png' and k in 'ABCDEF'):return 1024
    # Non-hero waste cups are less than 140 px across even in the escalator approach.
    # Preserve all maps on the coffee, decals, bubbles and dust during G/H.
    if name.startswith('MACHINES_CLOCK_') and k not in 'AB':return 1024
    # The ladder/trash are far beyond the stores in section B. Their M/R/N textures
    # supply only subpixel detail. Lighting, camera, materials and geo are unchanged.
    if name.startswith(('ladder_sectioned_','trashbag_','round_spectacles_')):return 512
    if name.startswith(('plastic_broom_','cardboard_box_','wheelchair_')) and k in 'ABEF':return 512
    if name.startswith('MACHINES_SCREENS_') and k in 'EFG':return 768
    if name in {'Diffuse.jpg','walls.png','stains.png','peel.png','paper.jpg','laminate2.jpg','carpet.png'}:return 1024
    if name in {'small.png','signs.png'}:return 2048 if k in 'CD' else 1024
    if name in {'covers.png','vhs.png'}:return 1536 if k in 'CD' else 1024
    if name=='posters.png':return 2048 if k in 'CDF' else 1024
    if name=='directory.png' and k!='B':return 768
    if name=='floorwear.png' and k not in 'BCD':return 1536
    if name=='terrazzo.png' and k not in 'BCD':return 1024
    if name in {'mural.png','menus.jpg'}:return 2048 if k in 'GH' else 1024
    # The same texture grade on both sides of the main power strike.
    if k in 'AB' and name in {'label.png','vend1.png','vend2.png','exit.png'}:return 512
    return None
@contextmanager
def resize(k,active=False):
    report={};undo=[]
    try:
        if active:
            for im,nodes in images().items():
                lim=cap(im,k)
                if not lim:continue
                loaded=im.has_data
                w,h=im.size[:]
                if max(w,h)<=lim:
                    if not loaded and not im.is_dirty:im.buffers_free()
                    continue
                x,y=(max(1,round(n*lim/max(w,h))) for n in (w,h))
                reduced=im.copy()
                undo.append((im,reduced,nodes))
                reduced.name='LOD_'+im.name
                reduced.scale(x,y)
                if (x,y)!=tuple(reduced.size):raise ValueError('scale error '+im.name)
                reduced.file_format='PNG'
                # Blender can retain the original packed bytes on a copied image.
                # Save the pixels to a seat-owned temporary PNG, then explicitly load
                # and pack the resulting file without mutating any source image.
                from pathlib import Path
                import os
                root=Path(__file__).resolve().parent
                tmp=root/'audit'/('tmp_lod_'+str(os.getpid())+'.png')
                tmp.parent.mkdir(parents=True,exist_ok=True)
                try:
                    reduced.filepath_raw=str(tmp)
                    reduced.save()
                    if reduced.packed_file:reduced.unpack(method='REMOVE')
                    reduced.filepath_raw=str(tmp)
                    reduced.reload()
                    reduced.pack()
                    reduced.filepath_raw='//textures/'+reduced.name+'.png'
                finally:tmp.unlink(missing_ok=True)
                if not reduced.packed_file:raise ValueError('pack error '+im.name)
                # Prove that the serialized PNG, independently of the dirty in-memory image,
                # contains the new dimensions. A stale packed file defeats the memory savings.
                import struct
                head=reduced.packed_file.data[:24]
                if head[1:4]!=b'PNG' or struct.unpack('>II',head[16:24])!=(x,y):
                    raise ValueError('resized pixels not packed '+im.name)
                for node in nodes:node.image=reduced
                report[im.name]=dict(source=[w,h],image=reduced.name,size=[x,y],bytes=reduced.packed_file.size)
                if not loaded and not im.is_dirty:im.buffers_free()
        yield report
    finally:
        for im,reduced,nodes in reversed(undo):
            for node in nodes:node.image=im
            bpy.data.images.remove(reduced)


def invisible(k):
    # These small fasteners are less than a pixel from the opposing end of the building.
    # Keep the tread debris, glass, analog dial and all emissive geometry.
    extra=[]
    if k in 'ABCDGH':extra.append('DECAY_F_only_')
    if k in 'CD':
        extra.extend(['SHELL_floor_food','SHELL_palm_ring','SHELL_fountain',
                      'DECAY_litter_UPPER','DECAY_props_UPPER','DECAY_palms_COURT','DECAY_green_COURT',
                      'DECAY_webs_COURT','DECAY_wheelchair','DECAY_motes_COURT',
                      'SHELL_ledge','SHOPS_UP_TOYS_store','SHOPS_UP_BOOKS_store','SHOPS_UP_KITCHEN_store',
                      'SHOPS_UP_DRUG_store','SHOPS_UP_traces','SHOPS_UP_TAILOR_store',
                      'SHOPS_PRETZEL_front','SHELL_letter_'])
        extra.extend('MACHINES_ESC_'+n for n in ('Curled leaf','Drive','Sand in flutes','Plate rivet','Clip rivet','Cap stud','Star fracture','Guide clip','Tick','Emergency stop','Sleeve'))
        if k=='C':
            extra.extend(['SHOPS_ARCADE_dressing','MACHINES_ESC_Eastlight crushed','MACHINES_ESC_Pulverised'])
            extra.extend('SHOPS_FASHION_mann_'+n for n in 'ACDEFG')
            extra.extend('MACHINES_RIDE_'+n for n in ('Loose dust','Drive','Bulb socket','Mark','Star','Nose rivet','Seam rivet','Kick','Meter','Access screws'))
        else:
            extra.extend(['SHOPS_RECORD_','SHELL_BANNER_','SHOPS_JEWEL_front','DECAY_plastic_broom','DECAY_WetFloorSign_01',
                          'SHOPS_TV_dressing','SHOPS_TV_wave_1','SHOPS_TV_wave_2','SHOPS_TV_video_','SHOPS_TV_lagoon_','DECAY_round_spectacles'])
    if k in 'ABCDGH':
        extra.extend('MACHINES_ESC_'+n for n in ('Skirt screw','Shoe scuff','Skirt brush','Comb bolt','Quarter turn','Brush carrier'))
    if k in 'EFGH':
        extra.extend(['SHOPS_RECORD_dressing','SHOPS_TV_dressing','SHOPS_FASHION_dressing','SHOPS_RECORD_spinner',
                      'DECAY_plastic_broom','DECAY_round_spectacles','DECAY_webs_CONC','DECAY_webs_COURT',
                      'DECAY_litter_UPPER','SHOPS_UP_TOYS_store','SHOPS_UP_DRUG_store','SHOPS_UP_KITCHEN_store'])
        if k in 'EF':
            extra.extend(['SHELL_floor_food','SHELL_palm_ring','SHELL_ledge','DECAY_green_COURT','DECAY_tree_leaves',
                          'SHOPS_ARCADE_dressing','SHOPS_RECORD_groove_cans','SHOPS_RECORD_orbitw_cans'])
            extra.extend('MACHINES_RIDE_'+n for n in ('Drive','Nose rivet','Seam rivet','Mark','Step grip','Bulb socket','Access screws'))
        if k in 'GH':
            extra.extend(['SHELL_fountain','SHELL_ledge','SHOPS_RECORD_','SHOPS_TV_','SHELL_wall_tiles',
                          'SHOPS_JEWEL_front','SHOPS_PRETZEL_front','SHOPS_SHOES_dressing','SHOPS_ARCADE_dressing'])
        if k=='H':extra.extend(['SHELL_BANNER_','SHELL_planters','SHELL_gumball','SHOPS_UP_traces'])
    if k in 'EFG':
        extra.extend('MACHINES_CLOCK_'+n for n in ('Flaking felt','Retaining cup','Slotted screw','Slot','Enamel fixing','Lint hairs','Dust crumbs'))
        extra.extend('MACHINES_SCREENS_'+n for n in ('Tactile switch','Housing screw','Scuff','Bead eye','Coin compartment','Dust washer','Tuner legend'))
    if k in 'AB':
        extra.extend(['SHELL_floor_food','SHELL_palm_ring','SHOPS_FASHION_dressing','SHOPS_ARCADE_dressing',
                      'SHOPS_UP_TOYS_store','SHOPS_UP_TRAVEL_store','SHOPS_UP_KITCHEN_store','SHOPS_UP_DRUG_store',
                      'SHOPS_UP_BOOKS_store','SHOPS_UP_traces','SHOPS_UP_TAILOR_store','DECAY_litter_UPPER',
                      'DECAY_props_UPPER','SHELL_ledge','SHELL_letter_','DECAY_webs_ESC','DECAY_webs_CONC'])
        extra.extend('SHOPS_FASHION_mann_'+n for n in 'ACDEFG')
        extra.extend('MACHINES_ESC_'+n for n in ('Curled leaf','Drive','Sand in flutes','Plate rivet','Clip rivet','Cap stud',
                 'Eastlight crushed','Pulverised','Star fracture','Guide clip','Tick','Emergency stop','Sleeve'))
        extra.extend('MACHINES_RIDE_'+n for n in ('Loose dust','Drive','Bulb socket','Mark','Star','Nose rivet','Seam rivet','Kick','Meter','Access screws'))
        if k=='A':
            extra.extend(['SHOPS_FASHION_mann_','SHOPS_RECORD_dressing','SHOPS_TV_dressing','SHOPS_RECORD_spinner',
                          'SHOPS_RECORD_disc','SHOPS_RECORD_groove_cans','SHOPS_RECORD_orbitw_cans','SHOPS_TRAVEL_dressing',
                          'SHOPS_SHOES_dressing','SHOPS_JEWEL_front','SHOPS_PRETZEL_front','SHOPS_BACK_traces',
                          'DECAY_ladder_section','DECAY_trashbag','DECAY_litter_ESC','DECAY_webs_COURT','DECAY_wheelchair',
                          'DECAY_WetFloorSign_01','DECAY_props_CONC','DECAY_props_ESC','DECAY_litter_CONC','DECAY_green_COURT',
                          'SHELL_fountain','DECAY_fountain_water','DECAY_tree_leaves','DECAY_tree_wood','DECAY_ivy_'])
    if k in 'GH':extra.extend('MACHINES_ESC_'+n for n in ('Curled leaf','Drive','Sand in flutes','Plate rivet','Clip rivet','Cap stud','Eastlight crushed'))
    return tuple(extra)

def tiny(k,ob):
    # A/B see dark wall cases from the length of the mall. Retain dark cabinets,
    # marquee, frame and glass fronts. Keep lights calculated in the master.
    if k in 'CD' and ob.name.startswith('MACHINES_SCREENS_') and ob.type in {'MESH','CURVE'}:
        x=ob.matrix_world.translation.x
        if k=='D' and 5<x<19.4:return True
        if k=='C' and x>20:return max(ob.dimensions)<.32
    if k in 'ABCD' and ob.name.startswith('MACHINES_ESC_') and ob.type in {'MESH','CURVE'}:
        return max(ob.dimensions)<.085
    if k not in 'ABEFG' or not ob.name.startswith('MACHINES_SCREENS_'):return False
    if not ob.data or ob.type not in {'MESH','CURVE'}:return False
    return max(ob.dimensions)<(.30 if k=='A' else .21)

@contextmanager
def crop_court(s,cfg):
    # The lower corners of the filmback intersect the floor east of X=7.46m at
    # frames 274-378. Leave >1.6m guard for tall props, reflections and shadows.
    cut=cfg.get('court_min_x')
    if cut is None:
        yield {};return
    import bmesh,numpy as np
    saved=[];report={}
    try:
        for name in ('DECAY_litter_COURT','DECAY_green_COURT','DECAY_webs_COURT'):
            ob=s.objects.get(name)
            if not ob or ob.type!='MESH' or ob.modifiers or ob.data.shape_keys:continue
            src=ob.data;me=src.copy()
            ob.data=me;saved.append((ob,src,me))
            bm=bmesh.new()
            try:
                bm.from_mesh(me);row=ob.matrix_world[0]
                doomed=[v for v in bm.verts if row[0]*v.co.x+row[1]*v.co.y+row[2]*v.co.z+row[3]<cut]
                bmesh.ops.delete(bm,geom=doomed,context='VERTS')
                bm.to_mesh(me);me.update()
                report[name]=[len(src.polygons),len(me.polygons)]
            finally:bm.free()
        yield report
    finally:
        for ob,src,me in saved:
            ob.data=src;bpy.data.meshes.remove(me)

@contextmanager
def reduce_set(s,k,active):
    """Only in the serialized section. Remove redundant tessellation and solver detail."""
    report={};settings=[];meshes=[];map_undo=[]
    try:
        if active and k in 'FGH':
            # Frames here are beyond the switch on the ride. Reuse the selected map
            # at both inputs, preserving both node links and all animation channels.
            for mat in bpy.data.materials:
                tree=mat.node_tree
                if tree is None or not tree.nodes.get('DK_Swap'):continue
                left=tree.nodes.get('DK_Map');right=tree.nodes.get('DK_MapB')
                if left and right and left.image and right.image and left.image.name=='ground.exr':
                    assert tree.nodes['DK_Swap'].outputs[0].default_value>.999
                    map_undo.append((left,left.image));left.image=right.image
                    report['ground map']=right.image.name
        if active and k in 'ABCDEF':
            for ob in s.objects:
                if ob.name.startswith('DECAY_trashbag'):
                    for m in ob.modifiers:
                        if m.type=='SUBSURF' and m.render_levels>1:
                            settings.append((m,m.render_levels));m.render_levels=1
                            report[ob.name]='subsurf 1'
        if active and k in 'CD':
            import bmesh
            # Trim modular units to the lower bound of the reflections in the east-facing view.
            # Each tile, ledge or lump of litter is an independent component.
            for n in ['SHELL_wall_tiles','SHELL_ceiling_grid','SHELL_shopfronts','SHELL_lamp_bodies','SHELL_railing',
                      'DECAY_webs_CONC','DECAY_litter_CONC','DECAY_props_CONC','SHELL_planters']:
                ob=s.objects.get(n)
                if not ob or ob.type!='MESH' or ob.modifiers or ob.data.shape_keys:continue
                if k=='C' and n.startswith('DECAY_'):continue
                cut=5.8 if k=='C' else 13.75
                src=ob.data;me=src.copy();ob.data=me;meshes.append((ob,src,me))
                bm=bmesh.new()
                try:
                    bm.from_mesh(me);row=ob.matrix_world[0]
                    doomed=[v for v in bm.verts if row[0]*v.co.x+row[1]*v.co.y+row[2]*v.co.z+row[3]<cut]
                    doomed=set(doomed)
                    faces=[f for f in bm.faces if all(v in doomed for v in f.verts)]
                    bmesh.ops.delete(bm,geom=faces,context='FACES')
                    bm.to_mesh(me);me.update();report[n]=[len(src.polygons),len(me.polygons)]
                finally:bm.free()
        yield report
    finally:
        for node,im in map_undo:node.image=im
        for m,levels in settings:m.render_levels=levels
        for ob,src,me in reversed(meshes):ob.data=src;bpy.data.meshes.remove(me)
