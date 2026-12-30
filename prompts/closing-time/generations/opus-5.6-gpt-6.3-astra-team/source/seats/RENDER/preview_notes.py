"""Dry-check the final note builder using only the live receipts that exist."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from source_notes import *
rows={}
for path in (base/'records').glob('f????.json'):
    f=int(path.stem[1:]);row={}
    for kind in ('main','air'):
        q=path if kind=='main' else base/'air_records'/path.name
        if not q.exists():continue
        rec=load(q)
        rec['samples']=int(next(s.split('=')[-1] for s in rec['settings'] if s.startswith('samples=')))
        row[kind]=rec
    adj=base/'adjustments'/path.name
    if adj.is_file():row['correction']=load(adj)
    rows[str(f)]=row
snapshot={'rows':rows}
for r in load(base/'fg_override.json')['receipts']:
    assert rows[str(r['f'])]['air' if r['pass']=='air' else 'main']['sha256']==r['new']
out=report(snapshot,MIX_V6)
write(ROOT/'bench/provenance_preview.md',out)
print('RECEIPTS',len(rows))
for line in out.splitlines():
    if line.startswith(('- Main pass','- Air pass','| main | local','| H_v2e','| air | local')):print(line)
