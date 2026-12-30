"""Low-frequency, read-only telemetry for children of the local bl.py process."""
import os,ctypes as c,psutil,threading,time,json
from pathlib import Path
class Item(c.Structure):
    _fields_=[('instance',c.c_wchar_p),('state',c.c_uint32),('value',c.c_int64)]
class Counter:
    def __init__(self,name):
        self.pdh=c.WinDLL('pdh.dll');self.query=c.c_void_p();self.counter=c.c_void_p()
        if self.pdh.PdhOpenQueryW(None,None,c.byref(self.query)):raise RuntimeError('PDH open failed')
        path='\\GPU Process Memory(*)\\'+name
        if self.pdh.PdhAddEnglishCounterW(self.query,path,None,c.byref(self.counter)):raise RuntimeError(path)
        self.buffer=c.create_string_buffer(1024*256)
    def sample(self,pid):
        if self.pdh.PdhCollectQueryData(self.query):return -1
        n=c.c_uint32(0);capacity=c.c_uint32(len(self.buffer))
        rc=self.pdh.PdhGetFormattedCounterArrayW(self.counter,0x400,c.byref(capacity),c.byref(n),self.buffer)
        if rc:return -1
        entries=c.cast(self.buffer,c.POINTER(Item));name=f'pid_{pid}_'
        return round(sum(e.value for e in entries[:n.value] if e.state in (0,1) and e.instance.startswith(name))/1048576,1)
    def close(self):self.pdh.PdhCloseQuery(self.query)
def monitor(pid,out,stop=None,soft_rss=3660,soft_gpu=3730):
    with Path(out).open('w',encoding='utf8') as h:
        try:
            p=psutil.Process(pid);b=None
            dedicated=Counter('Dedicated Usage');shared=Counter('Shared Usage')
            while p.is_running():
                if b is None or not b.is_running():
                    b=next((kid for kid in p.children(recursive=True) if kid.name().lower()=='blender.exe'),None)
                if b:
                    v=dict(clock=round(time.time(),2),pid=b.pid,rss_mib=round(b.memory_info().rss/1048576,1),
                           dedicated_mib=dedicated.sample(b.pid),shared_mib=shared.sample(b.pid))
                    h.write(json.dumps(v)+'\n');h.flush()
                    target=' '.join(b.cmdline()).lower().replace('\\','/')
                    if (v['rss_mib']>=3760 or v['dedicated_mib']>=3810) and 'closing-time/farm/drive.py' in target and '/stage/' in target:
                        h.write(json.dumps({'limit':'memory','pid':b.pid})+'\n');h.flush()
                        b.terminate();break
                    if stop and (v['rss_mib']>=soft_rss or v['dedicated_mib']>=soft_gpu):
                        Path(stop).touch()
                        h.write(json.dumps({'rotate':True,'pid':b.pid})+'\n');h.flush()
                        stop=None
                time.sleep(.12 if b else .65)
            dedicated.close();shared.close()
        except (psutil.NoSuchProcess,psutil.ZombieProcess):pass
        except Exception as exc:h.write(json.dumps({'telemetry_error':str(exc)})+'\n')
def start(pid,out,**kwargs):
    t=threading.Thread(target=monitor,args=(pid,out),kwargs=kwargs,daemon=True);t.start();return t
if __name__=='__main__':
    d=Counter('Dedicated Usage');s=Counter('Shared Usage')
    print('PDH results',[(p.pid,d.sample(p.pid),s.sample(p.pid)) for p in psutil.process_iter() if p.name().lower()=='blender.exe'])
    d.close();s.close()
