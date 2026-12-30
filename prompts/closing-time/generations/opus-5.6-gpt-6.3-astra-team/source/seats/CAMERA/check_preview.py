"""Read the ISO BMFF sample tables directly, without an additional codec process."""
import sys,os,json,struct
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'common'))
import ct
src=Path(sys.argv[1]).resolve()
assert root in src.parents
f=src.open('rb')
def read(pos,n):
    f.seek(pos);return f.read(n)
def num(pos,n=4):return int.from_bytes(read(pos,n),'big')
def atoms(bounds):
    i,end=bounds
    while i+8<=end:
        hdr=8;l=num(i);k=read(i+4,4).decode('latin1')
        if l==0:l=end-i
        if l==1:l=num(i+8,8);hdr=16
        assert l>=hdr and i+l<=end,(k,i,l)
        yield k,(i+hdr,i+l)
        i+=l
def first(box,key):return next(b for k,b in atoms(box) if k==key)
def header(box):
    n=8 if num(box[0],1)==1 else 4
    q=box[0]+4+2*n
    return num(q),num(q+4,n)
boxes=(0,src.stat().st_size)
moov=first(boxes,'moov')
rate,duration=header(first(moov,'mvhd'))
r=dict(movie_seconds=duration/rate,faststart=moov[0]<first(boxes,'mdat')[0],size=src.stat().st_size)
for k,trak in atoms(moov):
    if k!='trak':continue
    mdia=first(trak,'mdia');h=first(mdia,'hdlr')[0]
    name=read(h+8,4).decode('ascii')
    scale,end=header(first(mdia,'mdhd'))
    stbl=first(first(mdia,'minf'),'stbl')
    idx=first(stbl,'stsz')[0];count=num(idx+8)
    desc=first(stbl,'stsd')[0];codec=read(desc+12,4).decode('ascii')
    d=r[name]=dict(codec=codec,count=count,track_seconds=end/scale,timescale=scale)
    edits=next((b for key,b in atoms(trak) if key=='edts'),None)
    if edits:
        m=first(edits,'elst')[0]
        width=8 if num(m,1)==1 else 4
        if num(m+4)==1:
            offset=int.from_bytes(read(m+8+width,width),'big',signed=True)
            d.update(presented_seconds=num(m+8,width)/rate,edit_offset_ticks=offset)
    if name=='vide':
        d.update(width=num(desc+40,2),height=num(desc+42,2),fps=count*scale/end)
    if name=='soun':
        d.update(channels=num(desc+32,2),sample_rate=num(desc+40,2))
print(json.dumps(r,indent=1));f.close()
assert r['faststart'] and abs(r['movie_seconds']-ct.t(ct.F_END+1))<.001
assert r['vide']['count']==ct.F_END and r['vide']['fps']==ct.FPS and r['vide']['codec']=='avc1'
assert r['soun']['codec']=='mp4a' and r['soun']['channels']==2 and r['soun']['sample_rate']==48000
report=(root/'board/preview/release_tracks.json') if src.parent==root/'final' else src.with_suffix('.tracks.json')
report.write_text(json.dumps(r,indent=1),encoding='utf8')
