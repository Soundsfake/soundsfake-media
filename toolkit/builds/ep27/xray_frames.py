"""Start/end frames for the X-ray swallow: earbud shrunk to ~60%, placed INSIDE the food pipe (start) and INSIDE the stomach (end)."""
import cv2, numpy as np
src = cv2.imread('/home/claude/remake/ep27/assets/g0.png')
x0, y0, x1, y1 = 290, 224, 338, 290                     # original earbud box (720x1280)
bud = src[y0:y1, x0:x1].copy()
hsv = cv2.cvtColor(bud, cv2.COLOR_BGR2HSV)
m = ((hsv[..., 2] > 200) & (hsv[..., 1] < 60)).astype(np.uint8) * 255
full = np.zeros(src.shape[:2], np.uint8); full[y0:y1, x0:x1] = cv2.dilate(m, np.ones((5, 5), np.uint8), iterations=2)
clean = cv2.inpaint(src, full, 9, cv2.INPAINT_TELEA)
cv2.imwrite('/home/claude/remake/ep27/assets/g0_clean.png', clean)
S = 0.6
sb = cv2.resize(bud, None, fx=S, fy=S, interpolation=cv2.INTER_AREA)
sm = cv2.GaussianBlur(cv2.resize(m, None, fx=S, fy=S, interpolation=cv2.INTER_AREA), (3, 3), 0)

def paste(img, cx, cy, ang=0):
    rgba = np.dstack([sb, sm]); h, w = rgba.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
    cos, sin = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(h * sin + w * cos) + 2, int(h * cos + w * sin) + 2
    M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
    r = cv2.warpAffine(rgba, M, (nw, nh)); a = r[..., 3:4] / 255.0 * 0.95
    px, py = int(cx - nw / 2), int(cy - nh / 2)
    roi = img[py:py + nh, px:px + nw].astype(float)
    img[py:py + nh, px:px + nw] = (roi * (1 - a) + r[..., :3] * a).astype(np.uint8)
    return img

cv2.imwrite('/home/claude/remake/ep27/assets/g1_start.png', paste(clean.copy(), 324, 262, 0))
cv2.imwrite('/home/claude/remake/ep27/assets/g1_end.png', paste(clean.copy(), 372, 1082, -35))
from PIL import Image
a = Image.open('/home/claude/remake/ep27/assets/g1_start.png').convert('RGB').resize((360, 640))
b = Image.open('/home/claude/remake/ep27/assets/g1_end.png').convert('RGB').resize((360, 640))
c = Image.open('/home/claude/remake/ep27/assets/g1_start.png').convert('RGB').crop((240, 190, 420, 340)).resize((360, 300))
d = Image.open('/home/claude/remake/ep27/assets/g1_end.png').convert('RGB').crop((280, 980, 480, 1180)).resize((300, 300))
sh = Image.new('RGB', (1380, 640)); sh.paste(a, (0, 0)); sh.paste(b, (360, 0)); sh.paste(c, (720, 0)); sh.paste(d, (1080, 0))
sh.save('/home/claude/remake/ep27/out/g1_frames.jpg', quality=88)
