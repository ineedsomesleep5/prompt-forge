"""LOOK: the one sky of the film, baked: cloud relief of a real overcast sky (Poly Haven overcast_soil_puresky, CC0) + our own dusk light.
Scene-linear radiance, u=.5 is +X, v=1 zenith. -> publish/tex/LOOK_sky.exr (8k half, camera + light), publish/tex/LOOK_sky_lo.npy (haze colour for post/haze.py)
python work/LOOK/bake_sky.py [width]"""
import sys, OpenEXR, numpy as np, cv2
W = int(sys.argv[1]) if len(sys.argv) > 1 else 8192; H = W // 2
def rd(p):
    with OpenEXR.File(p, separate_channels=True) as f:
        c = f.parts[0].channels; return np.stack([np.asarray(c[k].pixels, np.float32) for k in "RGB"], -1)
src = "8k" if W > 4096 else "4k"
a = rd(f"assets/ph/overcast_soil_puresky/overcast_soil_puresky_{src}.exr"); a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
L = a @ np.float32([.2126, .7152, .0722]); L = np.roll(L, int((.5 - .47) * W), 1)
# cloud relief = log luminance minus its wide blur (wrap in u)
lg = np.log(np.maximum(L, 1e-3)); pad = W // 4; q = cv2.resize(np.concatenate([lg[:, -pad:], lg, lg[:, :pad]], 1), None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA)
def bl(sx, sy): b = cv2.GaussianBlur(q, (0, 0), sigmaX=sx * W / 360 / 8, sigmaY=sy * W / 360 / 8); return cv2.resize(b, (W + 2 * pad, H), interpolation=cv2.INTER_LINEAR)[:, pad:-pad]
rel = lg - bl(22, 11); rel -= rel[: H // 2].mean(); rel = np.clip(rel, -1.6, 1.4)
u = (np.arange(W) + .5) / W; v = 1 - (np.arange(H) + .5) / H; az = -(u - .5) * 360; el = (v - .5) * 180      # az: + = +Y (left when looking +X)
AZ, EL = np.meshgrid(az.astype(np.float32), el.astype(np.float32)); g = lambda x, s: np.exp(-.5 * (x / s) ** 2); C = lambda *c: np.float32(c)
E = np.maximum(EL, 0)
# base dome: cold, darker overhead and behind (-X), a bit lighter low down
back = .5 + .5 * np.cos(np.radians(AZ)); low = np.exp(-E / 14)
dome = 1.12 * (.105 + .055 * low)[..., None] * C(.42, .66, 1.0) * (.98 + .14 * back)[..., None]
# the band: sun gone behind snow cloud, brighter to the left of the fortress. The cloud lid has a ragged lower edge (moved by the relief)
edge = E - 3.2 * bl(3, 1.2)[:, :] * 0 - 2.2 * rel
band = np.exp(-np.maximum(edge, 0) / 5.0) * (.40 * g(AZ - 12, 70) + .60 * g(AZ - 14, 34))
hot = np.exp(-np.maximum(edge, 0) / 2.6) * g(AZ - 17, 20)
sky = dome * np.exp(.62 * rel)[..., None] + .62 * band[..., None] * C(1.0, .845, .70) * np.exp(.30 * rel)[..., None] + .30 * hot[..., None] * C(1.0, .72, .49)
# a second, thinner tear in the cloud higher up, cooler
tear = g(EL - 15 - 3 * np.sin(np.radians(AZ * 2.1 + 20)), 2.6) * g(AZ - 4, 34) * np.clip(rel + .15, 0, 1); sky += (.30 * tear)[..., None] * C(.80, .84, .90)
# light of the burning fortress on the cloud base above it (az -6): dull, wide, broken up by the relief
glow = g(AZ + 7, 21) * g(EL - 9, 9) * np.exp(1.0 * rel); sky += (.018 * glow)[..., None] * C(1.0, .34, .10)
# below the horizon (never seen where WORLD's ground is): snow in that light
dn = np.clip(-EL / 3, 0, 1)[..., None]; hz = sky[H // 2 - 2:H // 2 - 1]; snow = (.085 + .05 * back)[..., None] * C(.52, .73, 1.0)
sky = np.where(EL[..., None] < 0, hz * (1 - dn) * .8 + snow * dn, sky).astype(np.float32)
Y = sky @ np.float32([.2126, .7152, .0722]); up = np.sin(np.radians(E)) * np.cos(np.radians(EL)) * (EL > 0)
print("mean radiance over the dome (cos-weighted): %.3f   max %.2f   band centre %.2f  zenith %.3f  back horizon %.3f" % ((Y * up).sum() / up.sum(), Y.max(), Y[H // 2 - W // 200, int(W * .455)], Y[5].mean(), Y[H // 2 - W // 200, 5]))
fw = np.cos(np.radians(AZ)) * np.cos(np.radians(EL)); w = np.maximum(fw, 0) * np.cos(np.radians(EL)); print("facing +X wall, albedo 1: %.3f   facing -X wall: %.3f" % ((Y * w).sum() / w.sum(), (Y * np.maximum(-fw, 0) * np.cos(np.radians(EL))).sum() / w.sum()))
h = {"compression": OpenEXR.DWAA_COMPRESSION, "type": OpenEXR.scanlineimage}
with OpenEXR.File(h, {"RGB": np.ascontiguousarray(sky.astype(np.float16))}) as f: f.write("publish/tex/LOOK_sky.exr")
np.save("publish/tex/LOOK_sky_lo.npy", cv2.resize(sky, (720, 360), interpolation=cv2.INTER_AREA))
s = sky[int(H * .28):int(H * .52)]; s = cv2.resize(s, (1920, int(1920 * s.shape[0] / s.shape[1])), interpolation=cv2.INTER_AREA); cv2.imwrite("tmp/LOOK/sky.png", (np.clip(s[..., ::-1] * 1.0, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
