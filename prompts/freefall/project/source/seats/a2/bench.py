"""Render at most 40 native consecutive frame tests in the same master sequence as A3."""
from pathlib import Path
import bpy,ctypes,sys,time,os,subprocess,csv,json,statistics
if sys.platform=='win32':
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
sys.path[:0]=[str(D),str(ROOT/'seats/o1'),str(ROOT/'common')]
import master,presets,freefall_common as ff
opt=dict(s.split('=',1) for s in sys.argv[sys.argv.index('--')+1:])
# An optional per-job settings file lets the same queued turn switch to the
# native test when a shared slot opens too late for a separate preview run.
ticket=D/'benchmark'/(opt['id']+'.json')
if ticket.is_file():
    opt=json.loads(ticket.read_text(encoding='utf-8-sig'))
    print('A2 UPDATED TEST',opt,flush=True)
frames=master.frame_list(opt['f'])
if len(frames)>40 or not frames:raise ValueError(len(frames))
out=D/'benchmark'/opt['id'];out.mkdir(parents=True,exist_ok=True)
cfg=json.loads(opt.get('cfg','{}'))
# Record a compact description of the files behind every test. Production can
# move ahead without invalidating the measurements or losing their provenance.
import hashlib,platform,datetime
sources=[ROOT/p for p in ['common/freefall_common.py','seats/o1/master.py','seats/o1/still.py',
    'seats/o1/camera.py','seats/o2/build.py','seats/o2/motion.py','seats/a1/build.py',
    'layout/pieces.npz','layout/kinds.json','layout/subjects.json','seats/o3/build.py']]
sources += [D/p for p in ['presets.py','lighting.py','air.py','materials.py','opticmaps.py','caustics.py','build.py','bench.py','house.exr','stage.exr','wreck.exr']]
manifest=dict(time=datetime.datetime.now().isoformat(),blender=bpy.app.version_string,arguments=opt,
              motion=json.loads((ROOT/'seats/o2/cache/current.json').read_text()),
              sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources if p.is_file()})
(out/'manifest.json').write_text(json.dumps(manifest,indent=2))
for key,prop,tp in [('n','samples',int),('th','adaptive_threshold',float),('m','adaptive_min_samples',int),('b','max_bounces',int),('fw','filter_width',float),('ic','sample_clamp_indirect',float)]:
    if key in opt:cfg[prop]=tp(opt[key])
res=tuple(map(int,opt.get('res','1920x1080').split('x')))
log=out/'vram.csv'
sample_file=log.open('w')
monitor=subprocess.Popen(['nvidia-smi','--query-gpu=memory.used,utilization.gpu,temperature.gpu','--format=csv,noheader,nounits','-lms','450'],stdout=sample_file,creationflags=0x08000000)
S=bpy.context.scene
try:
    start=time.perf_counter()
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    ff.setup_render(S,32,res,motion_blur=True)
    assert any('5090' in d.name and d.use for d in bpy.context.preferences.addons['cycles'].preferences.devices)
    result=master.assemble(S)
    assert all(result.get(k) for k in ['a1','a2','o2','o3']),result
    R=S.render
    R.resolution_x,R.resolution_y,R.resolution_percentage=*res,100
    R.use_compositing=R.use_sequencer=False
    im=R.image_settings
    im.file_format='OPEN_EXR';im.color_depth='16';im.color_mode='RGB';im.exr_codec='DWAA'
    prep=time.perf_counter()-start
    manifest['build_seconds']=prep
    manifest['schedule']=presets.SCHEDULE
    print('A2 SCENE',prep,flush=True)
    t0=time.perf_counter();rows=[]
    with (out/'timings.csv').open('w',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['frame','samples','threshold','min','bounces','scene','render','total','shutter','fstop'])
        for f in frames:
            a=time.perf_counter()
            n=presets.apply(S,f,cfg)
            if hasattr(master.o1cam,'shutter'):R.motion_blur_shutter=master.o1cam.shutter(f)
            S.frame_set(f)
            R.filepath=str(out/('temp_%04d.exr'%f))
            b=time.perf_counter()
            bpy.ops.render.render(write_still=True)
            os.replace(R.filepath,out/('%04d.exr'%f))
            c=time.perf_counter()
            row=(f,*n,round(b-a,4),round(c-b,4),round(c-a,4),round(R.motion_blur_shutter,4),round(S.camera.data.dof.aperture_fstop,3))
            print('A2 TEST',row,flush=True)
            w.writerow(row);fp.flush()
            rows.append(c-a)
    print('A2 RESULTS',len(rows),'min/mean/max',min(rows),statistics.mean(rows),max(rows),'seconds with setup',(time.perf_counter()-start)/len(rows),flush=True)
finally:
    monitor.terminate();monitor.wait(timeout=5);sample_file.close()
    memory=[int(x.split(',')[0]) for x in log.read_text().splitlines() if x.split(',')[0].isdigit()]
    manifest['peak_gpu_mib']=max(memory) if memory else None
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2))
    print('A2 GPU peak MiB',max(memory) if memory else 'unknown',flush=True)
# Outside render timing. All inspection stills use the common curve on delivered linear EXRs.
for f in frames:
    raw=out/('%04d.exr'%f)
    master.save(ff.tonemap(master.read(raw)),raw.with_suffix('.png'))

