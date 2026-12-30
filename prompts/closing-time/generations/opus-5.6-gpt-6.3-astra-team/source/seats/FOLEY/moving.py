"""Motion-to-contact transforms shared by the dry build and Blender readback.
The control laws mirror MACHINES' small.spin and ride.motion inside power time.
"""
from pathlib import Path
import numpy as np
import json
def fan_angle(t):
    u=np.maximum(t-.088,0.)
    p=2*np.pi*.54*(u-.97*(1-np.exp(-u/.97)))
    return p+.041*np.sin(t*39)*np.exp(-4.41*t)+.011*np.sin(2*p)
def ride_phase(t):
    return .68*(t-.073*(1-np.exp(-21*t)))
def pitch(t):
    p=2*np.pi*ride_phase(t)
    return -.166*(1-np.exp(-7.1*t))*(np.sin(p)+.089*np.sin(2*p+.31))+.026*np.sin(56*t)*np.exp(-7*t)
def extremes(length,fps):
    t=np.arange(0,int(round(length*fps))+1)/fps
    a=pitch(t)
    minima=np.where((a[1:-1]<a[:-2])&(a[1:-1]<=a[2:])&(a[1:-1]<-.10))[0]+1
    maxima=np.where((a[1:-1]>a[:-2])&(a[1:-1]>=a[2:])&(a[1:-1]>.10))[0]+1
    return t[minima],t[maxima]
def dust_source():
    """Select the motion readback matching the exact assembly's ride."""
    import os
    here=Path(__file__).resolve().parent
    root=here.parents[1]
    project=Path(os.environ.get('CT_MIX_ASSEMBLY') or root/'master').resolve()
    if not project.is_relative_to(root):
        raise ValueError('Assembly path must be inside the project')
    stamp=project/'build.json'
    # The v2d patch only replaces B and E-H. Director locked C and D
    # to v2b at 00:21. Their ride cannot be inferred from a v2d test bake.
    if project==(root/'master'/'v2d').resolve():
        stamp=root/'master'/'v2b'/'build.json'
    if stamp.is_file():
        ride=json.loads(stamp.read_bytes()).get('inputs',{}).get('RIDE',{})
        if 'mtime' in ride and 'bytes' in ride:
            signature=str(ride['mtime'])+'_'+str(ride['bytes'])
            matched=here/'checks'/('ride_contacts_'+signature+'.json')
            if matched.is_file():
                return matched
            print('Unrecorded ride revision. Using the original landing envelope until motion readback.')
    return here/'checks'/'ride_contacts.json'
def dust_offsets():
    path=dust_source()
    if not path.is_file():return []
    d=json.loads(path.read_text())
    return d['clusters']
