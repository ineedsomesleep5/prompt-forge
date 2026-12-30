"""Independent check of shutdown timing in the native, defocused hall."""
from picture import *

def peak(frame,previous):
    # Coherent dimming. Average a square area one sixteenth of frame width
    # in each RGB channel before testing colour loss. This avoids letting a
    # single bright pixel, a moving rim, or a small fixture slip choose a time.
    size=frame.shape[1]//16
    delta=previous.astype(F)-frame.astype(F)
    block=cv2.boxFilter(delta,-1,(size,size),normalize=True)
    cut=size//2
    change=block[cut:-cut,cut:-cut]
    i,j,c=np.unravel_index(np.argmax(change),change.shape)
    return dict(drop=round(float(change[i,j,c]),4),x=int(j+cut),y=int(i+cut),channel='BGR'[c],side=size)
def run(folder,tag):
    index=index_frames(folder)
    timeline,cam,pinned=matching_timeline(print_info())
    groups={r['id']:r['frame'] for r in timeline if r['type']=='bank_off'}
    contact={r['id']:r for r in placements() if r['id'] in groups and r['priority']}
    begin=min(groups.values())-10
    end=max(groups.values())+6
    traces={}
    previous=None
    for f in range(begin,end+1):
        if f not in index:previous=None;continue
        frame=cv2.imread(str(index[f]))
        if frame is None:previous=None;continue
        frame=frame[:frame.shape[0]//2].copy()
        if previous is not None:traces[f]=peak(frame,previous)
        previous=frame
    rows={}
    for name,ev in groups.items():
        window=list(range(ev-4,ev+5))
        if not all(i in traces for i in window):continue
        ranked=sorted(window,key=lambda i:traces[i]['drop'],reverse=True)
        best,second=ranked[:2]
        high=traces[best];strength=high['drop']
        delay=contact[name]['onset_ms']
        ratio=strength/max(.01,traces[second]['drop'])
        item=dict(peak_frame=best,peak=high,programmed=ev,second=second,
            runner_up=traces[second]['drop'],ratio=round(ratio,3),onset_ms=delay,
            offset_f=round(ev-best+ct.FPS*delay/1000,4),
            clear=bool(ratio>1.5 and strength>=6.))
        rows[name]=item
        print(name,ev,best,item['offset_f'],item['ratio'],item['clear'],high)
    writejson(QC/(tag+'_shutdown_pixels.json'),dict(mix=print_info()['version'],assembly_inputs=pinned,
        groups=rows,traces=traces,method='Largest single-channel decline averaged over a square one sixteenth of the frame width in the upper half of the image. Search four frames either side. Report clear only above six code values and 1.5 times the next largest event in the nine-frame interval. This is an additional test of a shared light change.'))
if __name__=='__main__':run(Path(sys.argv[1]),sys.argv[2])
