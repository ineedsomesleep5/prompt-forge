import subprocess,sys,pathlib
root=pathlib.Path(__file__).resolve().parent
for script in ['build.py','verify.py','compare.py']:
 subprocess.run([sys.executable,str(root/script)],cwd=root.parent,check=True)
