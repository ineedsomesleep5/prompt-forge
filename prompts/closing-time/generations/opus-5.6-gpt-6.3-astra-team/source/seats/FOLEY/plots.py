from dsp import *
from PIL import Image,ImageFont,ImageDraw
def sonogram(x,sr,width=605,height=166,range_db=66,lim=16500):
    # Log-frequency view, long window on the bottom, short one on top
    tile=np.zeros((height,width))
    frequencies=np.geomspace(lim,38,height)
    for win,low,high in [(256,1650,30000),(1024,338,1650),(4096,0,338)]:
        idx=(frequencies>low)&(frequencies<=high)
        win=min(win,len(x))
        xp=np.pad(x,win//2+1)
        ix=np.linspace(0,len(x)-1,width).astype(int)[:,None]+np.arange(win)
        y=abs(np.fft.rfft(xp[ix]*np.hanning(win),axis=1)).T/win**.72
        tile[idx]=y[(frequencies[idx]*win/sr).round().astype(int)]
    db=np.clip(1+20/range_db*np.log10(tile/(tile.max()+1e-16)+1e-8),0,1)
    lut=np.array([[3,9,16],[6,28,47],[8,63,85],[7,126,142],[115,197,176],[251,198,99],[255,253,238]],float)
    img=Image.fromarray(np.stack([np.interp(db,np.linspace(0,1,len(lut)),a) for a in lut.T],axis=-1).astype('uint8'))
    draw=ImageDraw.Draw(img)
    for f in [120,400,1000,3000,8000]:
        y=int(np.argmin(abs(frequencies-f)))
        draw.line((0,y,9,y),fill='#efeee1')
        draw.text((10,y-7),str(f),fill='#efeee1')
    return img
def panel(name,pairs,columns=2,h=176,w=596):
    thumb=Image.new('RGB',((w+18)*columns+10,(h+38)*ceil(len(pairs)/columns)+10),'#12202a')
    draw=ImageDraw.Draw(thumb)
    for i,(label,x,sr) in enumerate(pairs):
        a,b=(i%columns)*(w+18)+10,(i//columns)*(h+38)+10
        draw.text((a,b),f'{label}   |   {len(x)/sr:.3f} s',fill='#eff8f7',font=ImageFont.load_default(size=15))
        thumb.paste(sonogram(x,sr,w,h),(a,b+22))
    thumb.save(BASE/'checks'/(name+'.png'))
if __name__=='__main__':
    import sys
    keys=sys.argv[1:] or [file.stem for file in REF.glob('*.ogg')]
    prefix='references_subset_' if sys.argv[1:] else 'references_'
    for i in range(0,len(keys),6):
        panel(prefix+str(i),[(k,*reference(k)) for k in keys[i:i+6]])
