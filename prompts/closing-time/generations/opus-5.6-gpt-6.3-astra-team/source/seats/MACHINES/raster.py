"""Original arcade marquees and indexed CRT character ROM. Contact sheets are not displayed in scene."""
import cv2 as cv,numpy as np,random,math
from pathlib import Path
cv.setNumThreads(2)
OUT=Path(__file__).resolve().parent/'art'
def save(name,pic):
    cv.imwrite(str(OUT/(name+'.png')),pic[:,:,::-1])
# 5x7 character set, rows from top, bit 4 at left
font={
'A':[14,17,17,31,17,17,17],'B':[30,17,17,30,17,17,30],'C':[15,16,16,16,16,16,15],
'D':[30,17,17,17,17,17,30],'E':[31,16,16,30,16,16,31],'F':[31,16,16,30,16,16,16],
'G':[15,16,16,23,17,17,15],'H':[17,17,17,31,17,17,17],'I':[14,4,4,4,4,4,14],
'J':[7,2,2,2,2,18,12],'K':[17,18,20,24,20,18,17],'L':[16,16,16,16,16,16,31],
'M':[17,27,21,21,17,17,17],'N':[17,25,21,21,19,17,17],'O':[14,17,17,17,17,17,14],
'P':[30,17,17,30,16,16,16],'Q':[14,17,17,17,21,18,13],'R':[30,17,17,30,20,18,17],
'S':[15,16,16,14,1,1,30],'T':[31,4,4,4,4,4,4],'U':[17,17,17,17,17,17,14],
'V':[17,17,17,17,17,10,4],'W':[17,17,17,21,21,27,17],'X':[17,17,10,4,10,17,17],
'Y':[17,17,10,4,4,4,4],'Z':[31,1,2,4,8,16,31],'0':[14,17,19,21,25,17,14],
'1':[4,12,4,4,4,4,14],'2':[30,1,1,14,16,16,31],'3':[30,1,1,14,1,1,30],
'4':[2,6,10,18,31,2,2],'5':[31,16,16,30,1,1,30],'6':[14,16,16,30,17,17,14],
'7':[31,1,2,4,8,8,8],'8':[14,17,17,14,17,17,14],'9':[14,17,17,15,1,1,14],
'.':[0,0,0,0,0,6,6],'-':[0,0,0,31,0,0,0],':':[0,12,12,0,12,12,0],
'/':[1,1,2,4,8,16,16], ' ':[0]*7}
names=['LUNAR SHRIKE','VOLTAGE FINCH','METEOR GROTTO','PYLON SKATER','BLEEP ARMADA','COPPER COMBER']
colours=[((79,237,253),(251,80,167),(48,24,90)),((255,110,39),(255,224,73),(35,25,86)),
         ((125,239,73),(250,145,67),(30,49,71)),((255,71,148),(46,210,234),(66,14,78)),
         ((241,176,50),(41,255,181),(20,58,87)),((252,103,41),(149,238,241),(82,28,66))]
cream=(255,245,210);dark=(7,5,18)
def say(a,s,x,y,c,size=1,italic=False,wide=1):
    n=int((len(s)*6-1)*size*wide);x-=n//2
    for letter in s:
        for j,row in enumerate(font[letter]):
            for i in range(5):
                if row&(16>>i):
                    xx=x+int(size*wide*i)+int((6-j)*size*.24 if italic else 0)
                    yy=y+j*size
                    a[yy:yy+size,xx:xx+max(1,round(size*wide))]=c
        x+=round(6*size*wide)
def title(a,s,x,y,c1,c2,k):
    for d in (3,2,1):say(a,s,x+d,y+d,c2,k,True)
    say(a,s,x,y,c1,k,True)
def starfield(a,n,r):
    for _ in range(n):
        x=r.randint(0,a.shape[1]-1);y=r.randint(0,a.shape[0]-1)
        val=r.choice([45,60,105,187,246])
        a[y,x]=[val*.9,val*.82,val]
        if val==246:
            cv.line(a,(x-1,y),(x+1,y),(121,153,192))
            cv.line(a,(x,y-1),(x,y+1),(121,153,192))
def screen(i,score):
    r=random.Random(191+i)
    a=np.zeros((192,256,3),np.uint8);a[:]=dark
    red,yellow,blue=colours[i]
    for y in range(192):a[y]=np.array(blue)*(.062+max(0,1-abs(y-103)/80)**2)
    starfield(a,168,r)
    if score:
        title(a,'HIGH SCORES',128,19,red,blue,3)
        cv.line(a,(31,48),(224,48),yellow,1)
        for j,t in enumerate(['KAY','MEL','SAM','EVE','JAY']):
            namescore=f'{j+1}  {t}   {82500+1400*i-17300*j:05d}0'
            say(a,namescore,128,57+20*j,cream if j==0 else yellow if j<3 else red,2)
    else:
        top,bottom=names[i].split(' ')
        for j in range(7):
            y=114+int(1.56**j*3)
            cv.line(a,(0,y),(255,y),blue)
        for j in range(15):
            cv.line(a,(128+(j-7)*9,113),(128+(j-7)*49,162),blue)
        if i in (0,1,4):
            cv.circle(a,(128,87),54,blue,-1)
            for y in range(42,139,4):
                l=int(math.sqrt(54**2-(y-87)**2))
                cv.line(a,(128-l,y),(128+l,y),yellow if y<80 else red,1)
            # spacecraft with asymmetric winglets, mirrored pixel geometry
            for side in (-1,1):
                def poly(pts,c):cv.fillPoly(a,[np.int32([(128+side*(x+i*2),y) for x,y in pts])],c)
                poly([(0,88),(16,89),(49,87),(62,71),(60,106),(32,116),(17,143),(4,134),(0,152)],dark)
                poly([(3,99),(12,104),(53,90),(55,82),(53,102),(25,113),(10,136),(14,113),(4,120)],red)
                poly([(17,106),(53,92),(32,103),(13,112)],cream)
                poly([(8,112),(6,140),(1,130),(2,113)],yellow)
        else:
            for u in range(0,256,6):
                h=98+int(23*math.sin(u*.041+i))+r.randrange(24)
                cv.rectangle(a,(u,h),(u+7,149),blue,-1)
                cv.rectangle(a,(u,h),(u+7,h+2),red,-1)
            for j in range(8):
                u=28+j*29;v=r.randint(89,125);cv.circle(a,(u,v),r.randint(1,4),yellow,1)
            for d in (0,1,2):
                x=105+19*d;y=98+6*d
                cv.fillPoly(a,[np.int32([(x,y),(x+29,y+6),(x,y+13),(x+5,y+6)])],(red,yellow,cream)[d])
        title(a,top,126,14,cream,red,4)
        title(a,bottom,126,48,yellow,blue,5)
    cv.rectangle(a,(49,161),(207,183),dark,-1)
    say(a,'INSERT COIN',128,165,cream,2)
    return a
def badge(i):
    r=random.Random(611+i)
    a=np.zeros((144,512,3),np.uint8)
    c,d,b=colours[i]
    for j in range(144):a[j]=np.asarray(b)*(.49+.47*math.sin(j*.024))
    starfield(a,244,r)
    for u in range(9):
        cv.line(a,(0,17+u*7),(129,137+u*3),d,2)
        cv.line(a,(369,6+u*5),(511,80+u*6),c,3)
    for x in (24,489):cv.circle(a,(x,72),18,c,3)
    for s in (1,-1):
        cv.line(a,(35,72+s*40),(477,72+s*40),c,2)
    title(a,names[i],249,49,cream,d,5)
    return a
def sideart(i):
    a=np.zeros((512,256,3),np.uint8)
    c,d,b=colours[i];a[:]=b
    for j in range(46):
        cv.line(a,(0,36+j*14),(255,-125+j*14),dark,7)
    starfield(a,245,random.Random(901+i))
    for j in range(8):cv.ellipse(a,(101,248),(87,31+j*6),-37,0,360,c if j%2 else d,2)
    cv.circle(a,(132,230),51,d,-1)
    cv.circle(a,(120,224),45,b,-1)
    for j in range(5):
        cv.line(a,(47+j*10,393),(168+j*5,113),c if j<3 else d,4)
    title(a,names[i].split()[0],127,77,c,b,4);title(a,names[i].split()[1],127,390,d,b,4)
    return a
def television(n):
    im=np.zeros((384,512,3),np.uint8)
    if n==12:
        for x,c in enumerate([(217,219,216),(235,218,40),(52,210,213),(56,202,61),(214,50,192),(216,49,44),(39,53,201)]):
            im[:250,int(512*x/7):int(512*(x+1)/7)]=c
            im[250:293,int(512*x/7):int(512*(x+1)/7)]=c[::-1] if x%2==0 else (17,17,23)
        im[293:,:91]=(21,45,91);im[293:,91:184]=(236,236,234);im[293:,184:277]=(51,16,77)
        im[293:,311:365]=25;im[293:,406:445]=18
    if n==13:
        im[:]=[16,51,162]
        say(im,'VIDEO 1',105,47,(140,250,207),3)
    if n==14:
        im[:]=[32,42,55]
        for i in range(16):
            cv.line(im,(i*32,0),(i*32,383),cream,1)
            cv.line(im,(0,i*32),(511,i*32),cream,1)
        cv.circle(im,(256,192),155,cream,-1)
        for i,c in enumerate([(251,179,16),(63,204,215),(86,196,64),(219,63,129),(212,50,39),(21,42,152)]):
            im[139:188,130+42*i:172+42*i]=c
            im[201:236,130+42*i:172+42*i]=(41*i,41*i,41*i)
        im[89:129,164:348]=dark
        say(im,'CHANNEL 8',256,101,cream,3)
        for i in range(30):im[249:281,171+6*i:174+6*i]=dark
        cv.circle(im,(256,192),157,dark,5)
    if n==15:
        a=cv.imread(str(OUT/'homevideo.png'))[:,:,::-1]
        im[:]=cv.resize(a,(512,384),interpolation=cv.INTER_AREA)
        im[309:318]=np.roll(im[309:318],9,axis=1)
        say(im,'PAUSE',86,44,(16,36,48),3);say(im,'PAUSE',84,42,cream,3)
        say(im,'JUL  4 1994',367,318,(16,36,48),3);say(im,'JUL  4 1994',365,316,cream,3)
    return im
if __name__=='__main__':
    atlas=np.empty((1536,2048,3),np.uint8)
    marquees=np.zeros((864,512,3),np.uint8)
    sides=np.zeros((1024,768,3),np.uint8)
    for i in range(16):
        x=i%4*512;y=i//4*384
        a=cv.resize(screen(i//2,i%2),(512,384),interpolation=cv.INTER_NEAREST) if i<12 else television(i)
        atlas[y:y+384,x:x+512]=a
    for i in range(6):
        marquees[144*i:144*i+144]=badge(i)
        x=i%3*256;y=i//3*512
        sides[y:y+512,x:x+256]=sideart(i)
    save('atlas',atlas);save('marquees',marquees);save('sides',sides)
    save('lineup',cv.resize(atlas,(896,672),interpolation=cv.INTER_AREA))
