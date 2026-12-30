"""Register only FOLEY's verified and staged alternatives. MIX owns the roll-up."""
from verify import *
def merge(tag):
    old=SOUND/'LEDGER_FOLEY.csv'; extra=SOUND/('LEDGER_FOLEY_'+tag+'.csv')
    def read(path):
        with path.open(encoding='utf-8-sig',newline='') as stream:
            return {r['name']:r for r in csv.DictReader(stream)}
    names=read(old);delta=read(extra)
    assert all((SOUND/k).is_file() for k in delta)
    for key,value in delta.items():
        if key in names:assert names[key]==value,key
        else:names[key]=value
    temp=SOUND/'LEDGER_FOLEY.tmp'
    with temp.open('w',encoding='utf-8',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(next(iter(names.values()))));w.writeheader();w.writerows(names.values())
    assert read(temp)==names
    temp.replace(old)
    print('Alternate ledger',len(delta),'FOLEY total',len(names))
if __name__=='__main__':merge(sys.argv[1])
