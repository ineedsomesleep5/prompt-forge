"""Photograph-based readback of the powered ceiling fan.

Sample concentric rings in the projected plane of the five wooden blades.
Extract their orientation from the fifth angular harmonic of the warm wood relative to the concrete.
The reference phase from the dry generator is consulted after measuring the
image. No motion curve is used to find an edge or select a measurement.
"""
from picture import *
import importlib.util

def vane(img,cam,frame,hub):
    # Static blade footprint and local plane from MACHINES small.impeller.
    r=np.linspace(.25,.644,20)[:,None]
    a=np.linspace(0,TAU,400,endpoint=False)[None,:]
    xyz=np.stack(np.broadcast_arrays(r*np.cos(a),r*np.sin(a),-.033),axis=2)
    q=cam['frames'][frame-1]
    rot=Rotation.from_quat(np.roll(q['quat'],-1))
    local=rot.inv().apply((xyz+hub-q['pos']).reshape(-1,3))
    x,y,z=local.T
    h,w=img.shape[:2]
    scale=q['lens']/cam['sensor']*w/-z
    u=(w/2+x*scale).reshape(xyz.shape[:2])
    v=(h/2-y*scale).reshape(u.shape)
    if z.max()>=0 or u.min()<1 or v.min()<1 or u.max()>w-2 or v.max()>h-2:return
    rgb=cv2.remap(img,u.astype(F),v.astype(F),cv2.INTER_LINEAR)
    blue,green,red=rgb.astype(F).transpose(2,0,1)
    # Painted blade edges can be darker OR lighter than the roof.
    # Brown wood has far more red than blue, unlike the mottled grey plaster.
    value=(red-blue)/(green+11.)
    chroma=value-np.median(value,axis=1,keepdims=True)
    harmonic=(chroma*np.exp(5j*a)).mean(axis=1)
    vector=harmonic.mean()
    coherence=abs(vector)/max(np.mean(np.abs(harmonic)),1.e-7)
    amplitude=abs(vector)/max(np.mean(abs(chroma)),.01)
    angle=np.angle(vector)/5
    return dict(frame=int(frame),angle_rad=round(float(angle),6),
        coherence=round(float(coherence),4),amplitude=round(float(amplitude),4),
        diameter_px=round(float(max(np.ptp(v),np.ptp(u))),2))

def drive_timing(use,start,law,motor_ms):
    """Estimate movement threshold and timing from the observed fifth harmonic.

    Fit the static orientation with the pre-roll alone. A positive shift delays
    the model. A shift is a trajectory fit, independent of the transient test.
    """
    frames=np.array([r['frame'] for r in use])
    obs=np.array([r['angle_rad'] for r in use])
    if not len(frames) or (frames<start).sum()<10 or (frames>=start).sum()<35:return None
    if not set(range(start-6,start+7))<=set(frames):return None
    wrap=lambda v:np.angle(np.exp(5j*v))/5
    static=np.angle(np.mean(np.exp(5j*obs[frames<start])))/5
    data=wrap(obs-static)
    pre=np.rad2deg(data[frames<start])
    threshold=max(2.,3.*np.std(pre))
    onset=next((int(f) for f,a in zip(frames,np.rad2deg(data)) if f>=start-4 and abs(a)>=threshold),None)
    delays=np.arange(-300,301)*.01
    ids=np.flatnonzero(frames>=start)
    def fit(f,x):
        t=(f[:,None]-start-delays[None,:])/ct.FPS
        residual=wrap(x[:,None]+law(np.maximum(0.,t)))
        error=np.rad2deg(np.sqrt(np.mean(residual*residual,axis=0)))
        j=int(np.argmin(error))
        return dict(best_shift_f=round(float(delays[j]),2),rms_deg=round(float(error[j]),3),
            rms_if_one_early=round(float(error[200]),3),rms_at_cue=round(float(error[300]),3),
            rms_if_one_late=round(float(error[400]),3))
    sequence=fit(frames[ids],data[ids])
    # Place the already measured images a frame earlier and later. Same
    # angular measurements and no regenerated ideal trajectory in these tests.
    shifted={str(d):fit(frames[ids]+d,data[ids])['best_shift_f'] for d in (-1,1)}
    assert all(abs(shifted[str(d)]-sequence['best_shift_f']-d)<=.011 for d in (-1,1))
    position=round(float(motor_ms)*ct.FPS/1000,4)
    return dict(static_samples=len(pre),static_jitter_deg=round(float(np.std(pre)),3),
        threshold_deg=round(float(threshold),3),first_crossing=onset,
        displacement_deg=round(float(np.degrees(data[frames==onset][0])),3) if onset else None,
        motor_minus_first_f=round(start+position-onset,4) if onset else None,
        in_motion_samples=len(ids),fit=sequence,shift_test=shifted,
        motor_minus_model_f=round(position-sequence['best_shift_f'],4),
        odd=fit(frames[ids[::2]],data[ids[::2]]),even=fit(frames[ids[1::2]],data[ids[1::2]]))

def run(folder,tag):
    files=index_frames(folder)
    events,cam,_=matching_timeline(print_info())
    event=next(e for e in events if e['id']=='FAN')
    t0=event['frame']
    f0=t0-round(.7*ct.FPS); f1=t0+round(3.4*ct.FPS)
    rows=[]
    for f in sorted(i for i in files if f0<=i<=f1):
        img=cv2.imread(str(files[f]))
        if img is None:continue
        measured=vane(img,cam,f,np.array(event['pos']))
        if measured:rows.append(measured)
    if not rows:
        print('No fan in frame');return
    spec=importlib.util.spec_from_file_location('vane_motion',ROOT/'seats'/'FOLEY'/'moving.py')
    moving=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(moving)
    # Compare modulo the spacing of five identical vanes. The initial
    # orientation is fixed at modelling time in MACHINES.small.impeller.
    for r in rows:
        predicted=.138-float(moving.fan_angle(max(0.,(r['frame']-t0)/ct.FPS)))
        diff=np.angle(np.exp(5j*(r['angle_rad']-predicted)))/5
        r['phase_error_degrees']=round(float(np.degrees(diff)),3)
        r['dry_angle_rad']=round(predicted,6)
        r['usable']=r['amplitude']>=.17 and r['coherence']>=.8 and r['diameter_px']>=20
    use=[r for r in rows if r['usable']]
    errors=[abs(r['phase_error_degrees']) for r in use]
    steady=[r for r in use if r['frame']<t0]
    direct=next(r for r in placements() if r['id']=='FAN')
    out=dict(audio=print_info()['version'],start_frame=t0,motor_onset_ms=direct['onset_ms'],
        observed=len(rows),accepted=len(use),pre_start=len(steady),
        median_abs_deg=round(float(np.median(errors)),3) if errors else None,
        p90_abs_deg=round(float(np.percentile(errors,90)),3) if errors else None,
        drive=drive_timing(use,t0,moving.fan_angle,direct['onset_ms']),
        limitation='Fivefold blade symmetry. Coverage and skylight contrast vary. Initial torsion and later spin-up are separate from the electrical impulse.',rows=rows)
    writejson(QC/(tag+'_rotor.json'),out)
    print({k:v for k,v in out.items() if k not in ('rows','limitation')})
    if len(rows)<=5:print(rows)
if __name__=='__main__':run(Path(sys.argv[1]),sys.argv[2])
