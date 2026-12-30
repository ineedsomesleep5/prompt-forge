"""real photos for study only: Wikimedia Commons search -> ref/look/NN_*.jpg + sheet"""
import requests, os, re, sys, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
H = {"User-Agent": "reference-fetch/1.0 (study tool)"}; OUT = "ref/look"
Q = sys.argv[1:] or ["snow field dusk bonfire", "Up Helly Aa torches galley burning", "winter battle reenactment snow", "burning house night snow", "blue hour snow field village", "samurai armour snow", "bonfire snow night people", "Hokkaido winter dusk snow field", "wildfire dusk silhouette smoke", "torch procession snow", "snowfall forest dusk", "Dondo yaki fire festival snow"]
def s(q):
  import time
  for k in range(4):
   try:
    r = requests.get("https://commons.wikimedia.org/w/api.php", params=dict(action="query", format="json", generator="categorymembers", gcmtitle="Category:" + q, gcmtype="file", gcmlimit=8, prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=960), headers=H, timeout=30).json()
    time.sleep(.4); return [(q, p["title"], p["imageinfo"][0]["thumburl"], p["imageinfo"][0]["extmetadata"].get("LicenseShortName", {}).get("value", "?")) for p in r.get("query", {}).get("pages", {}).values() if p.get("imageinfo")]
   except Exception as e: time.sleep(2 + 3 * k)
  print("no answer", q); return []
def g(t):
    try:
        r = requests.get(t[2], headers=H, timeout=40); a = cv2.imdecode(np.frombuffer(r.content, np.uint8), 1); return t, a
    except Exception as e: return t, None
with ThreadPoolExecutor(4) as P: L = [x for y in map(s, Q) for x in y]; R = [x for x in P.map(g, L) if x[1] is not None]
n0 = len([f for f in os.listdir(OUT) if f.endswith(".jpg")]); T = []
with open(os.path.join(OUT, "list.txt"), "a", encoding="utf-8") as fo:
    for i, (t, a) in enumerate(R):
        n = f"{n0+i:02d}"; cv2.imwrite(f"{OUT}/{n}.jpg", a); fo.write(f"{n} | {t[1]} | {t[3]} | {t[2]}\n"); h, w = a.shape[:2]; k = min(320 / w, 214 / h); b = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); c = np.zeros((214, 320, 3), np.uint8); c[:b.shape[0], :b.shape[1]] = b; cv2.putText(c, n, (4, 206), 0, .6, (0, 255, 255), 2); T.append(c)
while len(T) % 6: T.append(np.zeros((214, 320, 3), np.uint8))
for j in range(0, len(T), 36): cv2.imwrite(f"tmp/LOOK/ref_{n0+j}.png", np.vstack([np.hstack(T[k:k + 6]) for k in range(j, min(len(T), j + 36), 6)]))
print(len(R), "photos")
