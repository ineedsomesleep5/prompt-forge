from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parent;d=root.parent/'downloads/sound'
src=json.loads((d/'sources.json').read_text())
rows=['# Chess War recording ledger','',
'All 34 individual sound recordings are [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). No attribution is required for these recordings. Optional acknowledgement follows.','',
'> Field recordings and foley by Freesound contributors. Orchestral one-shots by Versilian Studios, VSCO 2 Community Edition.','',
'The original arrangement uses isolated bass drum, frame, timpani, tuba and horn recordings from [VSCO 2 CE](https://versilian-studios.com/vsco-community/). Layered horns provide the choral effect. No existing musical passage was sampled. Edits include excerpting, pitch and speed changes, reversal, EQ, pans, delays, convolution with a drum decay and dynamics. The snow slide combines a real stone avalanche and glacier calving. Wind through grass and flapping cloth stand in for wheat.','',
'Ogg sources via [Rez SFX v1.3.0](https://github.com/RezAIT00/rezsfx/blob/v1.3.0/SOURCES.md). Compilation acknowledgement for [FSD50K](https://doi.org/10.5281/zenodo.4060432), Eduardo Fonseca, Xavier Favory, Jordi Pons, Frederic Font and Xavier Serra, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Individual clips are CC0.','',
'|Local recording|Source page|Author|Licence|','|---|---|---|---|']
hashes={}
for k,(title,author,url) in sorted(src.items()):
 p=next(d.glob(k+'.*'));hashes[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
 if k=='blade':author='DenysFontanarosa (Denys)'
 rows.append(f'|{p.name}|[{title}]({url})|{author.replace("_","&#95;")}|CC0 1.0|')
(root/'CREDITS.md').write_text('\n'.join(rows)+'\n',encoding='utf8')
(d/'sha256.json').write_text(json.dumps(hashes,indent=2));print(len(hashes))

