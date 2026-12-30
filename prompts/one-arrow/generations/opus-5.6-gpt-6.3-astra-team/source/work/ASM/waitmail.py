"""wait up to N seconds; leave as soon as there is mail for ASM or a file matching PATTERN has text; prints mail + state of the cut"""
import subprocess,sys,time; N=float(sys.argv[1]); t=time.time(); P=[r'venv\Scripts\python.exe','tools/msg.py','read','ASM']; out='no new mail'
while time.time()-t<N:
    out=subprocess.run(P,capture_output=True,text=True,encoding='utf-8',errors='replace').stdout.strip()
    if out and 'no new mail' not in out: break
    time.sleep(6)
print(out); subprocess.run([P[0],'work/ASM/roughstat.py']); sys.path.insert(0,'tools'); import qlock as q; print('free',round(q.free_gb(),1),'out',round(q.outstanding(),1),q.running('gpu'),q.running('scene'))
