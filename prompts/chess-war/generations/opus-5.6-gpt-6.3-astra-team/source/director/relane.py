"""restarts one of MY lanes with other options, only while its job still WAITS in the queue (no Blender of it is running): python director/relane.py chess-b 18744 30"""
import sys, time, subprocess, re
lane, pid, block = sys.argv[1:4]; log = r"{{FOLDER}}\director\work\final_%s.log" % lane; t0 = time.time()
while time.time()-t0 < 3000:
    s = open(log, encoding="utf8", errors="replace").read()[-6000:]; i = max(s.rfind(lane+" start "), 0); tail = s[i:]
    if i and "] in queue" not in tail and "waiting" in tail and "your turn" not in tail and "FRAME" not in tail:
        c = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Process -Filter 'ProcessId=%s').CommandLine" % pid], capture_output=True, text=True).stdout
        if "final_render.mjs" not in c or lane not in c: print("PID is not my lane:", c); sys.exit(1)
        print(time.strftime("%H:%M:%S"), "waiting in the queue, restart", lane, subprocess.run(["taskkill", "/PID", pid, "/T", "/F"], capture_output=True, text=True).stdout[-300:]); time.sleep(2)
        subprocess.run(["powershell", "-NoProfile", "-Command", "Start-Process -WindowStyle Hidden node -ArgumentList '\"{{FOLDER}}/director/final_render.mjs\" --lane %s --block %s'" % (lane, block)]); time.sleep(8); print(open(log, encoding="utf8", errors="replace").read()[-300:]); sys.exit(0)
    time.sleep(1)
print("no waiting moment found"); sys.exit(2)
