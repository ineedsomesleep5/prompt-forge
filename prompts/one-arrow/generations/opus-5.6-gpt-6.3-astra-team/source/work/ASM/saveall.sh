# T_ test: save a section, lock it by hand, open it like the farm
for x in "$@"; do r=$(venv/Scripts/python.exe -c "import json;a,b=json.load(open('core/sections.json'))['$x'];print(f'{a}-{b}')")
venv/Scripts/python.exe tools/q.py scene --prio --timeout 400 -- --python core/film.py -- --sec $r --save T_$x > tmp/asm_save_$x.log 2>&1
cp render/scenes/T_$x.blend render/locked/T_$x.blend && venv/Scripts/python.exe tools/q.py cpu --prio --gb 9 --timeout 200 -- --python work/ASM/t_open.py -- render/locked/T_$x.blend > tmp/asm_open_$x.log 2>&1; done
