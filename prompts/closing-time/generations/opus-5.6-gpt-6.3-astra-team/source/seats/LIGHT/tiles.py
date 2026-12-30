import sys, cv2; a = cv2.imread(sys.argv[1]); c = int(sys.argv[2]); w = a.shape[1] // c; h = w * 9 // 16
for i in range(a.shape[0] // h * c): cv2.imwrite(f"{sys.argv[1][:-4]}_t{i}.png", a[i // c * h:(i // c + 1) * h, i % c * w:(i % c + 1) * w])
