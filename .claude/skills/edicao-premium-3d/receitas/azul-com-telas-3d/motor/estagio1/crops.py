import cv2, numpy as np
im = cv2.imread('frames/full_FX3_9063.png', cv2.IMREAD_UNCHANGED); im = (im/257).astype(np.uint8)
def crop(name, x, y, w, h, scale=2):
    c = im[y:y+h, x:x+w]
    # boost contrast of log image for viewing
    c = cv2.normalize(c, None, 0, 255, cv2.NORM_MINMAX)
    c = cv2.resize(c, (w*scale, h*scale), interpolation=cv2.INTER_NEAREST)
    cv2.imwrite(f'frames/crop_{name}.jpg', c)
crop('pin', 2600, 1100, 300, 220, 3)
crop('earring', 1580, 640, 260, 260, 3)
crop('bg_window_left', 0, 1400, 500, 500, 1)
crop('bg_top', 1200, 0, 1600, 600, 1)
