"""stroke directions of the scan -> orientation field (structure tensor), numpy/cv2 only"""
import cv2, numpy as np
cv2.setNumThreads(4)
R = r"D:\Blender Videos\museum"
im = cv2.imread(R+r"\reference\paintings\starry.jpg"); print(im.shape)
im = cv2.resize(im, (1920, 1520), interpolation=cv2.INTER_AREA)
lab = cv2.cvtColor(im.astype(np.float32)/255, cv2.COLOR_BGR2LAB); J = 0
for k, w in ((0, 1.), (1, 1.), (2, 1.)):
    g = cv2.GaussianBlur(lab[..., k], (0, 0), 1.6); gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    J = J+w*np.stack([gx*gx, gy*gy, gx*gy], -1)
J = J/(J[..., :1]+J[..., 1:2]+20.)                      # every stroke counts the same, not only the loud ones
S = cv2.GaussianBlur(J, (0, 0), 13)
d = S[..., 0]-S[..., 1]; o = 2*S[..., 2]; th = .5*np.arctan2(o, d)+np.pi/2; coh = np.sqrt(d*d+o*o)/(S[..., 0]+S[..., 1]+1e-6)
np.savez_compressed(R+r"\worlds\starry\work\orient.npz", th=th.astype(np.float32), coh=coh.astype(np.float32))
# LIC to look at it
rng = np.random.default_rng(1); n = rng.random(th.shape).astype(np.float32); H, W = th.shape
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); acc = n.copy(); vx, vy = np.cos(th), np.sin(th)
for s in (1, -1):
    px, py = xx.copy(), yy.copy(); ox, oy = s*vx, s*vy
    for i in range(22):
        ux = cv2.remap(vx, px, py, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE); uy = cv2.remap(vy, px, py, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
        k = np.sign(ux*ox+uy*oy); k[k == 0] = 1; ox, oy = ux*k, uy*k; px, py = px+ox, py+oy; acc += cv2.remap(n, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
acc = np.clip((acc/45-.5)*4+.5, 0, 1); out = (acc*255).astype(np.uint8); out = cv2.merge([out]*3); out = np.clip(out*.6+im*.4, 0, 255).astype(np.uint8)
cv2.imwrite(R+r"\worlds\starry\work\orient.jpg", cv2.resize(out, (1440, 1140))); print("coh", np.percentile(coh, [5, 25, 50, 75]))
