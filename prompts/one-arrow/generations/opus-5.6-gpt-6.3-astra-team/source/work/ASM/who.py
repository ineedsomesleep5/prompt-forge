import sys,os,subprocess,json; sys.path.insert(0,'tools'); import qlock as q
o=json.loads(subprocess.run(['powershell','-NoProfile','-Command',"Get-CimInstance Win32_Process -Filter \"Name='blender.exe'\" | Select-Object ProcessId,CommandLine,@{n='T';e={$_.CreationDate.ToString('HH:mm:ss')}} | ConvertTo-Json -Compress"],capture_output=True,text=True).stdout)
for p in (o if isinstance(o,list) else [o]): c=p['CommandLine'] or ''; print(p['ProcessId'],p['T'],round(q.proc_gb(p['ProcessId']) or 0,1),'GB',c[c.find('--python'):][:170])
print('free',round(q.free_gb(),1),'out',round(q.outstanding(),1))
