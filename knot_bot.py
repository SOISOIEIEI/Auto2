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
