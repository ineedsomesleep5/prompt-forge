"""CPU guard for closing-time. Keeps the PC's network alive: the PC loses Ethernet at 95%+ CPU.
Pins every project blender / ffmpeg / python process to a few logical cores, at below-normal priority,
shrinks that set when the whole PC gets busy, and pauses the newest project job as a last resort.
Also keeps the PC awake. One copy only. Log: tools/guard.log, live state: tools/cpu.json"""
import psutil, time, json, os, sys, ctypes, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); KEY = "closing-time"
NAMES = {"blender.exe", "ffmpeg.exe", "python.exe", "pythonw.exe"}
WIDE = list(range(6, 16)); MID = list(range(8, 16)); TIGHT = list(range(10, 14))
STOP = datetime.datetime(2026, 12, 30, 8, 0)
ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
def log(m):
    with open(os.path.join(HERE, "guard.log"), "a", encoding="utf8") as f: f.write(f"{datetime.datetime.now():%H:%M:%S} {m}\n")
def mine():
    out = []
    for p in psutil.process_iter(["pid", "name", "create_time"]):
        if (p.info["name"] or "").lower() not in NAMES or p.pid == os.getpid(): continue
        try:
            s = " ".join(p.cmdline()).lower().replace("\\", "/")
            if KEY in s or KEY in p.cwd().lower(): out.append(p)
        except (psutil.Error, OSError): pass
    return out
paused = {}; mask = WIDE; hist = []; psutil.cpu_percent(); last = 0
log("guard started")
import traceback
while datetime.datetime.now() < STOP:
  try:
      time.sleep(1.5); c = psutil.cpu_percent(); hist = (hist + [c])[-4:]; avg = sum(hist) / len(hist)
      new = TIGHT if avg > 86 else MID if avg > 78 else WIDE if avg < 66 else mask
      if new is not mask: log(f"cpu {avg:.0f}% -> cores {len(new)}"); mask = new
      ps = mine()
      for p in ps:
          try:
              if p.cpu_affinity() != mask: p.cpu_affinity(mask)
              if p.nice() != psutil.BELOW_NORMAL_PRIORITY_CLASS: p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
          except (psutil.Error, OSError): pass
      if avg > 90 or c > 94:
          live = [p for p in ps if p.pid not in paused and p.info["name"].lower() != "python.exe"]
          if live:
              p = max(live, key=lambda q: q.info["create_time"])
              try: p.suspend(); paused[p.pid] = (p, time.time()); log(f"cpu {c:.0f}% PAUSED {p.info['name']} {p.pid}")
              except (psutil.Error, OSError): pass
      elif paused and avg < 74:
          pid, (p, t) = next(iter(paused.items()))
          try: p.resume(); log(f"cpu {avg:.0f}% resumed {pid} after {time.time()-t:.0f}s")
          except (psutil.Error, OSError): pass
          paused.pop(pid, None)
      if time.time() - last > 10:
          last = time.time()
          with open(os.path.join(HERE, "cpu.json"), "w") as f: json.dump({"time": f"{datetime.datetime.now():%H:%M:%S}", "cpu_avg": round(avg), "project_jobs": len(ps), "cores_allowed": len(mask), "paused": list(paused)}, f)
  except Exception:
      log(traceback.format_exc()); time.sleep(2)
for p, _ in paused.values():
    try: p.resume()
    except psutil.Error: pass
