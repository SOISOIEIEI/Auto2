"""เก็บหญ้าน็อตกราส: กดเลข 1 2 3 4 ตามที่ขึ้นบนจอ ทีละตัว (พัฒนาโดย SOISOI)"""
import base64

import cv2
import numpy as np

KEY_DELAY = 0.30     # รอกี่วินาทีหลังเลขขึ้น / ระหว่างปุ่ม
RETRY = 1.0          # กดแล้วจุดไม่ขยับภายในเวลานี้ กดซ้ำ
SCAN = {"1": 0x02, "2": 0x03, "3": 0x04, "4": 0x05}
_ATLAS = cv2.imdecode(np.frombuffer(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAEAAAAAUCAAAAAAYHWTjAAACw0lEQVQ4EW3BXWiVZQAA4OfToJi1DP8SDLQGm1SQBEk6WrFGELJzluwrYoHMiHLrmIILjLrwopoXah4zSZ2KUeJ34Y4XWSwioQ26kvDGNQthoRYHUZQVKL6955t/q54nkTvYhTST66tb1kb101OHRNPrN+ho4vjIhV1X3BJQLpGIVnW1itIMS7p73TRRHFK3uYfrf3rgbqzZc1Wu/kAR5RKJJ+d3vSyXZqi0Y7hYXVJ5CE2j72/CtnWeX7sCn62RKx4RlUskxxfPcWFsqSjNEFCdg75+DDcHXF45RM+2u7iYDolmfv10pUC5RHJ+nj8KPwVRmiGgcBSNpzDcPNbA962i6iy8tUuUFXasQ7lE8nCbod8EUZqh0k7hKBpPYbh5/kdzF51tFVVncfqZc3juyPjjAeUSiVwQpZlodq+vRtHXj+FmzK0/jcdG7mNgteibF148FlAukcgFUZq5w4/L0TTqhhmHVnDk1b/R8sPG/usB5RKJXBClmdu69zJRHFLz2kxeWebiwU1VLDx5tuW8gHKJRC6I0sxtlXYGVqvp/WSamu1rRbM/7+jZSUC5RCIXRGnmlr3drB6Qe6qV3vtn4OTKMa/v3tmD8QWUSyRyQZRmburvUy0Ou8O9+zumUS3+fPKell/w9nb2vXFNIhdEaWZS3WCbE4VxU219ByNXW7ZsFH3bgkd/lcgFUZrJNVYaHS34t87D/kciF0RppqZtsM67m9UsHxx5s6HtA7nOw/7j0ngiF0RpJurrN1EcUlM32OZ0w191cp2HRY+YtKXAgU3XJhK5IEozVNqNFkbVNHb3ia7v3nBZdOIJfPieSQHlEomaBeOi9VsRTDWyjI3nqe9dNJ2B9ZfkHjyHMy+dkLCPZxeq2Y9Vpmpe2+mWNXuuqvl43tLFot+/qyQEd/iiy1TJ9PoNOppc3uHLM1dMGmtwQ+UfTDzxAtRVWuwAAAAASUVORK5CYII="), np.uint8), 0)
DIGITS = {c: _ATLAS[:, i * 16:(i + 1) * 16] for i, c in enumerate("1234")}


def read_number(img):
    """img = กลางหน้าต่าง (สเกล 1080p, 120x132 เริ่มที่ x=กลางจอ-60, y=528)
    คืน (เลข, จำนวนจุดที่สว่างแล้ว) ถ้าไม่เจอคืน None"""
    bgr = img[..., :3]
    box = cv2.cvtColor(bgr[5:102, 6:104], cv2.COLOR_BGR2HSV)       # กรอบทองรอบตัวเลข
    edge = np.concatenate([box[:6].reshape(-1, 3), box[-6:].reshape(-1, 3)])
    gold = (edge[:, 0] > 15) & (edge[:, 0] < 35) & (edge[:, 1] > 90) & (edge[:, 2] > 130)
    if gold.mean() < 0.12:
        return None
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    ink = (gray[20:84, 25:85] > 150).astype(np.uint8) * 255
    if not ink.any():
        return None
    x, y, w, h = cv2.boundingRect(ink)
    if not (8 <= w <= 40 and 28 <= h <= 52):
        return None
    glyph = cv2.resize(ink[y:y + h, x:x + w], (16, 20), interpolation=cv2.INTER_AREA)
    scores = {c: cv2.matchTemplate(glyph, t, cv2.TM_CCOEFF_NORMED)[0, 0] for c, t in DIGITS.items()}
    best = max(scores, key=scores.get)
    if scores[best] < 0.75:
        return None
    dots = (gray[108:126, :] > 120).astype(np.uint8)
    return best, cv2.connectedComponents(dots)[0] - 1


def _frame(size):
    """ภาพเส้นกรอบสี่เหลี่ยมมุมมน ขนาด size พิกเซล ใช้ค้นหากรอบตัวเลข"""
    image = np.zeros((112, 112), np.uint8)
    lo, hi, r = 8, 103, 17
    for a, b in (((lo + r, lo), (hi - r, lo)), ((lo + r, hi), (hi - r, hi)),
                 ((lo, lo + r), (lo, hi - r)), ((hi, lo + r), (hi, hi - r))):
        cv2.line(image, a, b, 255, 3)
    for center, angle in (((lo + r, lo + r), 180), ((hi - r, lo + r), 270),
                          ((hi - r, hi - r), 0), ((lo + r, hi - r), 90)):
        cv2.ellipse(image, center, (r, r), angle, 0, 90, 255, 3)
    side = round(112 * size / 96)
    return cv2.GaussianBlur(cv2.resize(image, (side, side), interpolation=cv2.INTER_AREA), (5, 5), 1)


def find_number(img):
    """img = ภาพกลางจอ (กว้าง 0.8 และสูง 0.7 ของความสูงจอ เริ่มที่ 0.2) ความละเอียดเท่าไรก็ได้
    หากรอบทองของตัวเลขเอง คืน (เลข, จำนวนจุด) หรือ None"""
    bgr = img[..., :3]
    height, width = bgr.shape[:2]
    screen = height / 0.7
    left, right = round(width / 2 - 0.16 * screen), round(width / 2 + 0.16 * screen)
    top, bottom = round(0.18 * screen), round(0.52 * screen)
    hsv = cv2.cvtColor(bgr[top:bottom, left:right], cv2.COLOR_BGR2HSV)
    gold = cv2.GaussianBlur(cv2.inRange(hsv, (15, 80, 110), (35, 255, 255)), (5, 5), 1)
    if cv2.countNonZero(gold) < 0.15 * screen:
        return None
    matches = []                                        # (คะแนน, ขนาดกรอบ, x, y)
    for step in np.arange(0.6, 1.9, 0.03):
        size = 96 * step * screen / 1080
        template = _frame(size)
        if template.shape[0] >= min(gold.shape):
            break
        _, score, _, (x, y) = cv2.minMaxLoc(cv2.matchTemplate(gold, template, cv2.TM_CCOEFF_NORMED))
        if score > 0.3:
            matches.append((score, size, x + left, y + top))
    for _, size, x, y in sorted(matches, reverse=True)[:8]:    # ลองจากที่เหมือนที่สุด
        k = size / 96
        x0, y0 = round(x + (8 - 12) * k), round(y + (8 - 5) * k)   # มุมภาพ 120x132 ที่ read_number ใช้
        x1, y1 = x0 + round(120 * k), y0 + round(132 * k)
        if x0 >= 0 and y0 >= 0 and x1 <= width and y1 <= height:
            found = read_number(cv2.resize(bgr[y0:y1, x0:x1], (120, 132)))
            if found:
                return found
    return None


class Solver:
    def __init__(self):
        self.reset()

    def reset(self):
        self.last, self.sent, self.since, self.when = None, None, 0.0, 0.0

    def update(self, found, now):
        """คืนเลขที่ต้องกดตอนนี้ หรือ None"""
        if found != self.last:                      # เลขหรือจุดเปลี่ยน เริ่มจับเวลาใหม่
            self.last, self.since = found, now
            return None
        if now - self.since < KEY_DELAY:
            return None
        if self.sent == found and now - self.when < RETRY:
            return None
        self.sent, self.when = found, now
        return found[0]
