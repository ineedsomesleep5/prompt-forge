import sys, os, requests, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
ids = sys.argv[2:]; H = {"User-Agent": "asset-fetch/1.0"}
def g(i):
    try:
        r = requests.get(f"https://cdn.polyhaven.com/asset_img/primary/{i}.png?width=480", headers=H, timeout=30); a = cv2.imdecode(np.frombuffer(r.content, np.uint8), 1); return cv2.resize(a, (480, 240))
    except Exception as e: print(i, e); return np.zeros((240, 480, 3), np.uint8)
with ThreadPoolExecutor(8) as P: im = list(P.map(g, ids))
for a, i in zip(im, ids): cv2.putText(a, i, (6, 230), 0, .6, (0, 255, 255), 1, cv2.LINE_AA)
while len(im) % 4: im.append(np.zeros_like(im[0]))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(im[k:k + 4]) for k in range(0, len(im), 4)]))
