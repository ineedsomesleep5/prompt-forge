"""Energy, room width and short-time comparison measurements after a director review."""
from check import *

def capture(name=None):
    latest=readjson(QC/'last_build.json')
    if not name:name=latest['version']
    if name!=latest['version']:raise RuntimeError('Stem analysis requires the latest build')
    shared=ct.events()
    ev={e['id']:ct.t(e['frame']) for e in shared}
    t=lambda key:ev[key]
    start,stop=ct.BEATS['hero']
    seconds=dict(contactor=(t('CONTACTOR'),t('CONTACTOR')+.5),
        early_fall=(t('ESC')-.5,t('ESC')), strike=(t('ESC'),t('B5')), court=(t('COURT'),t('WEST')),
        hall=(t('HVAC')+1,ct.BEATS['table'][0]+1),
        record=(t('RECORD'),t('TV')-.78),tv=(t('TV'),t('FASHION')-.78),
        fashion=(t('FASHION'),t('ARCADE')-.78),arcade=(t('ARCADE'),t('ESC_START')-.29),
        jam=(t('ESC_JAM')-.05,t('ESC_JAM')+.13),wide=(start,stop),
        middle=(ct.BEATS['table'][0]+3,t('OFF_WEST')-1),last=(t('TICK_59'),t('TICK_59')+.1),
        ending=(t('TICK_59')+.1,SECONDS))
    for i,key in enumerate(('TV','FASHION','ARCADE'),1):
        seconds['prev'+str(i)]=(t(key)-1.39,t(key)-.86)
        seconds['gap'+str(i)]=(t(key)-.607,t(key)-.126)
    def metric(x):
        rmsd=lambda y:round(float(db(rms(y))),2)
        lo=band(x,100,400,4)
        impact=band(x,90,250,4)
        high=band(x,2000,6000,4)
        phone=simulate(x,'phone')
        output={}
        for k,(a,b) in seconds.items():
            y=window(x,a,b)
            m=y.mean(axis=1)
            d=(y[:,0]-y[:,1])*.5
            output[k]=dict(rms=rmsd(y),band_100_400=rmsd(window(lo,a,b)),band_90_250=rmsd(window(impact,a,b)),
                high=rmsd(window(high,a,b)),phone_rms=rmsd(window(phone,a,b)),
                side_rel=round(rmsd(d)-rmsd(m),2),peak=round(float(db(np.max(abs(y)))),2))
        return output
    y=snd(SOUND/('mix_'+name+'.wav'))
    report={'print':metric(y)}
    bed_names=('music','plant','atmosphere','reverb')
    bed=sum(snd(STEMS/(name+'.wav')) for name in bed_names)
    report['beds']=metric(bed)
    report['music']=metric(snd(STEMS/'music.wav'))
    report['other']=metric(y-snd(STEMS/'atmosphere.wav'))
    for i in (1,2,3):
        report['print']['gap'+str(i)]['change']=round(report['print']['gap'+str(i)]['rms']-report['print']['prev'+str(i)]['rms'],2)
    writejson(QC/(name+'_edit.json'),report)
    return report

def diff(before,after):
    initial=readjson(QC/(before+'_edit.json'))
    current=readjson(QC/(after+'_edit.json'))
    rows=[]
    for bus,names in [('print',('contactor','strike','court','record','tv','fashion','arcade','jam','hall','wide','middle','last','ending')),
           ('beds',('hall','record','tv','fashion','arcade','wide')),('music',('wide',)),('other',('ending',))]:
        for region in names:
            prior=initial[bus][region]
            post=current[bus][region]
            delta={k:round(v-prior[k],2) for k,v in post.items()}
            rows.append(dict(bus=bus,region=region,before=prior,after=post,delta=delta))
            print('%5s %11s  %6.2f -> %6.2f RMS  %+.2f dB  /  100-400 %+.2f  /  90-250 %+.2f  /  phone %+.2f  /  S:M %.2f'%(
                bus,region,prior['rms'],post['rms'],delta['rms'],delta['band_100_400'],delta['band_90_250'],delta['phone_rms'],post['side_rel']))
    print('shop threshold dB shifts',*[current['print']['gap'+str(i)]['change'] for i in range(1,4)])
    writejson(QC/(after+'_compare_'+before+'.json'),rows)
if __name__=='__main__':
    latest=readjson(QC/'last_build.json')['version']
    capture(latest)
    print('Captured',latest)
    if len(sys.argv)>1:diff(sys.argv[1],latest)
