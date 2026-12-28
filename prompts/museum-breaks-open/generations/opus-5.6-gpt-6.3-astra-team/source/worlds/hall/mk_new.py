"""more old pictures without faces -> tex/p_*.jpg, and the hands of the Creation of Adam as a crop"""
from PIL import Image
D = r"D:\Blender Videos\museum\downloads\hall\paintings"; R = r"D:\Blender Videos\museum\reference\paintings"; O = r"D:\Blender Videos\museum\worlds\hall\tex"
C = {"crows": (.01, .015, .99, .985), "almond": (.01, .01, .99, .96), "haystacks": (.01, .015, .99, .93), "redfuji": (.17, .03, .98, .97), "cafe": (.01, .01, .99, .97), "sunrise": (.01, .01, .99, .93)}
L = []
for k, (a, b, c, d) in C.items(): i = Image.open(D+"/%s.jpg" % k).convert("RGB"); w, h = i.size; i = i.crop((int(a*w), int(b*h), int(c*w), int(d*h))); i.save(O+"/p_%s.jpg" % k, quality=93); L.append(i); print(k, i.size)
i = Image.open(R+"/adam.jpg").convert("RGB"); print("adam full", i.size); L.append(i)
S = Image.new("RGB", (4*460, 2*400))
for n, i in enumerate(L): i = i.copy(); i.thumbnail((450, 390)); S.paste(i, (460*(n % 4), 400*(n//4)))
S.save(O+"/../sim/work/new.png")
i = Image.open(R+"/adam.jpg").convert("RGB").crop((812, 470, 1748, 930)); i = i.resize((i.width*2, i.height*2), Image.LANCZOS); i.save(O+"/p_adam.jpg", quality=93); print("adam hands", i.size); i.save(O+"/../sim/work/new2.png")
