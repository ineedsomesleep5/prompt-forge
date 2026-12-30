"""Compare the old and new last tick in memory without disturbing frozen sources."""
from check import *
import electrical
from unittest.mock import patch
def version(final):
    with patch.object(electrical,'out') as capture:
        electrical.tick(len(ct.events(type='tick'))-1,final)
    x=capture.call_args.args[1].copy()
    y=fade(band(x,29,None,2),.00022,min(.022,len(x)/SR*.08))
    return y*(amp(-3)/abs(y).max())
def run():
    before=version(False);after=version(True)
    def msec(t):return round(SR*t/1000)
    def attack(x):return round(float(db(rms(x[:msec(9)]))),3)
    z={'head_old_dbfs':attack(before),'head_final_dbfs':attack(after),'duration_ms':len(after)*1000/SR,
       'onset_ms':round(float(np.argmax(abs(after)>=.05*abs(after).max())/SR*1000),4),
       'last10ms_dbfs':round(float(db(rms(after[-msec(10):]))),2),'return_contact':False}
    print(z)
    assert abs(attack(before)-attack(after))<.2 and z['duration_ms']<90 and z['onset_ms']<3
    (CHECKS/'ratchet.json').write_text(json.dumps(z,indent=1))
if __name__=='__main__':run()
