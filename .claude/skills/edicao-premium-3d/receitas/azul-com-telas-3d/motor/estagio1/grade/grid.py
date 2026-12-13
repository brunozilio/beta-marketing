import cv2, sys
from common import *
for name in sys.argv[1:]:
    D = cst(load(f"src/{name}.png"))
    im = (np.clip(D, 0, 1) * 255).astype(np.uint8)[..., ::-1].copy()
    for x in range(0, 1080, 100):
        cv2.line(im, (x, 0), (x, 1919), (0, 255, 255) if x % 500 == 0 else (0, 160, 0), 1)
        cv2.putText(im, str(x), (x + 2, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
    for y in range(0, 1920, 100):
        cv2.line(im, (0, y), (1079, y), (0, 255, 255) if y % 500 == 0 else (0, 160, 0), 1)
        cv2.putText(im, str(y), (2, y - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
    cv2.imwrite(f"cst_preview/grid_{name}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 88])
