"""hold.py PID UNTIL_PID SECONDS : freeze a render (nothing is lost) while another finishes; always resumes, also on errors"""
import sys,time,ctypes; sys.path.insert(0,'tools'); import qlock as q
pid,other,N=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]); k=q._k(); h=k.OpenProcess(0x0800,False,pid); nt=ctypes.windll.ntdll; assert h; h=ctypes.c_void_p(h)
t=time.time(); base=max(q.proc_gb(pid) or 0,1); low=base
while time.time()-t<8:          # wait for a low moment of its swing
    g=q.proc_gb(pid) or 0; low=min(low,g)
    if g<low+.5 and g<base-2: break
    time.sleep(.1)
r=nt.NtSuspendProcess(h); print(time.strftime('%X'),'frozen at',round(q.proc_gb(pid) or 0,1),'GB, status',r,'free',round(q.free_gb(),1),flush=True); worst=99
try:
    while time.time()-t<N and q.proc_gb(other): worst=min(worst,q.free_gb()); time.sleep(.3)
finally: print('resume status',nt.NtResumeProcess(h),time.strftime('%X'),'other alive',q.proc_gb(other),'lowest free',round(worst,1),flush=True)
