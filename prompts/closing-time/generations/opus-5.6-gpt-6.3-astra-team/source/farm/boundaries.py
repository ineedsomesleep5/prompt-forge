"""Effective range if the authorized F/G handle comparison is accepted."""
from imaging import *
def shifted(base=None):
    if base is not None and base!=ROOT/'frames':return False
    p=ROOT/'frames/fg_override.json'
    if not p.is_file():return False
    doc=json.loads(p.read_text('utf8'))
    if (doc['frames'],doc['before'],doc['after'])!=('865-867','G_v2f','F_v2d') or not doc['approval']:raise ValueError('bad overlap receipt')
    return True
def requested(tag,values,base):
    if tag in ('G_v2f','G_v2f_air') and shifted(base):return [f for f in values if f>867]
    return values
def audit_frames(tag,values):
    if tag in ('F_v2d','F_v2d_air') and shifted():return values+[865,866,867]
    return requested(tag,values,ROOT/'frames')
def sections():
    data=json.loads((ROOT/'master/sections.json').read_text('utf-8-sig'))
    if shifted():
        data['G']['first']=868;data['F']['last']=867
    return data
