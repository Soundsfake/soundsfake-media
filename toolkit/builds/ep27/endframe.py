"""Code-made end frame for the bedroom clip: earbud removed from the ear, placed at the open mouth."""
import cv2, numpy as np
from PIL import Image
src = cv2.imread('/home/claude/remake/ep27/assets/b1.png')
# earbud bounding box in the ear (full-res 720x1280)
x0, y0, x1, y1 = 186, 310, 242, 390
bud = src[y0:y1, x0:x1].copy()
# mask: bright, low-saturation pixels = the white earbud
hsv = cv2.cvtColor(bud, cv2.COLOR_BGR2HSV)
m = ((hsv[..., 2] > 105) & (hsv[..., 1] < 95)).astype(np.uint8) * 255
m = cv2.dilate(m, np.ones((3, 3), np.uint8))
full = np.zeros(src.shape[:2], np.uint8); full[y0:y1, x0:x1] = cv2.dilate(m, np.ones((5, 5), np.uint8), iterations=4)
out = cv2.inpaint(src, full, 7, cv2.INPAINT_TELEA)
# paste the earbud, rotated to lie sideways, at the corner of the open mouth
rgba = np.dstack([bud, cv2.GaussianBlur(m, (3, 3), 0)])
ang = 70
h, w = rgba.shape[:2]
M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
cos, sin = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(h * sin + w * cos), int(h * cos + w * sin)
M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
rot = cv2.warpAffine(rgba, M, (nw, nh))
cx, cy = 348, 585          # inside the left corner of the open mouth
px, py = cx - nw // 2, cy - nh // 2
a = rot[..., 3:4] / 255.0
roi = out[py:py + nh, px:px + nw].astype(float)
out[py:py + nh, px:px + nw] = (roi * (1 - a) + rot[..., :3] * a * 0.92).astype(np.uint8)
cv2.imwrite('/home/claude/remake/ep27/assets/b1_end.png', out)
Image.open('/home/claude/remake/ep27/assets/b1_end.png').crop((120, 220, 480, 680)).resize((540, 690)).save('/home/claude/remake/ep27/out/b1_end_crop.jpg')
