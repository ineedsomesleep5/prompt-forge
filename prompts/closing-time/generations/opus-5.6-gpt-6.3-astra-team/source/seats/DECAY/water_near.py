"""Run once inside an opened section file (E, F, G) before saving. In the script that has the file open:  exec(open(r"{{FOLDER}}/seats/DECAY/water_near.py").read())
Hero wide f0793: soft ripple and uneven dust skin on the pink and teal water of the nearest third, only from f0630 on. Touches only the floor material. A second run changes nothing."""
import importlib.util as _iu
_s = _iu.spec_from_file_location("decay_near", r"{{FOLDER}}/seats/DECAY/decay_near.py"); _m = _iu.module_from_spec(_s); _s.loader.exec_module(_m); print("DECAY near water:", _m.near_water())
