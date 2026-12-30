p=r"{{FOLDER}}/seats/SHOPS/fashion.py"; t=open(p,encoding="utf8").read()
a='    d = np.load(f"{TEX}/mann_{name}.npz"); g = SG(); r = random.Random(seed); sk = skin()'; assert t.count(a)==1
t=t.replace(a,'    if "headless=1" in sys.argv: headless, hair = True, None      # director 00:35: every standing mannequin like the plaid one\n'+a)
if "import sys" not in t and "sys," not in t.split("def ")[0]: t="import sys\n"+t
open(p,"w",encoding="utf8").write(t)
