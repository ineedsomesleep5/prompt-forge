"""Adjacent excerpts for a narrow comparison. No changes to the workstation volume.
Both halves share the same gain and resampling method. A short silence separates.
"""
from hear import *
if __name__=='__main__':
    a,b,start,end,rate,channel=sys.argv[1:]
    start=float(start);end=float(end);rate=int(rate)
    assert a.isalnum() and b.isalnum() and 0<=start<end<=60
    old,new=[preview('mix_'+key+'.wav',start,end,0,rate,channel) for key in (a,b)]
    send(np.r_[old,np.zeros(rate//4),new],rate)
