"""เก็บหญ้าน็อตกราส: กดเลข 1 2 3 4 ตามที่ขึ้นบนจอ ทีละตัว (พัฒนาโดย SOISOI)"""
import base64

import cv2
import numpy as np

KEY_DELAY = 0.30     # รอกี่วินาทีหลังเลขขึ้น / ระหว่างปุ่ม
RETRY = 1.0          # กดแล้วจุดไม่ขยับภายในเวลานี้ กดซ้ำ
MISS = 0.5           # อ่านพลาดสั้นกว่านี้ ยังนับว่าเป็นเลขเดิม
NORM = 720           # ย่อจอลงเหลือเท่านี้ก่อนค้นหากรอบ จอใหญ่จะได้ไม่ช้า
_STEPS = [round(float(v), 2) for v in np.arange(0.6, 1.9, 0.03)]
_hit = []            # ขนาดกรอบที่เจอครั้งล่าสุด ลองก่อน
SCAN = {"1": 0x02, "2": 0x03, "3": 0x04, "4": 0x05}
_ATLAS = cv2.imdecode(np.frombuffer(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAEAAAAAUCAAAAAAYHWTjAAACw0lEQVQ4EW3BXWiVZQAA4OfToJi1DP8SDLQGm1SQBEk6WrFGELJzluwrYoHMiHLrmIILjLrwopoXah4zSZ2KUeJ34Y4XWSwioQ26kvDGNQthoRYHUZQVKL6955t/q54nkTvYhTST66tb1kb101OHRNPrN+ho4vjIhV1X3BJQLpGIVnW1itIMS7p73TRRHFK3uYfrf3rgbqzZc1Wu/kAR5RKJJ+d3vSyXZqi0Y7hYXVJ5CE2j72/CtnWeX7sCn62RKx4RlUskxxfPcWFsqSjNEFCdg75+DDcHXF45RM+2u7iYDolmfv10pUC5RHJ+nj8KPwVRmiGgcBSNpzDcPNbA962i6iy8tUuUFXasQ7lE8nCbod8EUZqh0k7hKBpPYbh5/kdzF51tFVVncfqZc3juyPjjAeUSiVwQpZlodq+vRtHXj+FmzK0/jcdG7mNgteibF148FlAukcgFUZq5w4/L0TTqhhmHVnDk1b/R8sPG/usB5RKJXBClmdu69zJRHFLz2kxeWebiwU1VLDx5tuW8gHKJRC6I0sxtlXYGVqvp/WSamu1rRbM/7+jZSUC5RCIXRGnmlr3drB6Qe6qV3vtn4OTKMa/v3tmD8QWUSyRyQZRmburvUy0Ou8O9+zumUS3+fPKell/w9nb2vXFNIhdEaWZS3WCbE4VxU219ByNXW7ZsFH3bgkd/lcgFUZrJNVYaHS34t87D/kciF0RppqZtsM67m9UsHxx5s6HtA7nOw/7j0ngiF0RpJurrN1EcUlM32OZ0w191cp2HRY+YtKXAgU3XJhK5IEozVNqNFkbVNHb3ia7v3nBZdOIJfPieSQHlEomaBeOi9VsRTDWyjI3nqe9dNJ2B9ZfkHjyHMy+dkLCPZxeq2Y9Vpmpe2+mWNXuuqvl43tLFot+/qyQEd/iiy1TJ9PoNOppc3uHLM1dMGmtwQ+UfTDzxAtRVWuwAAAAASUVORK5CYII="), np.uint8), 0)
DIGITS = {c: _ATLAS[:, i * 16:(i + 1) * 16] for i, c in enumerate("1234")}


def _glyphs(bgr):
    """ตัดตัวเลขออกจากพื้นหลัง ลองหลายระดับความสว่าง (จอสว่าง/HDR พื้นหลังจะปนมา)"""
    inner = bgr[20:84, 25:85]
    gray, low = cv2.cvtColor(inner, cv2.COLOR_BGR2GRAY), inner.min(axis=2)
    for plane, level in ((gray, 150), (gray, 190), (gray, 220), (low, 190), (low, 215)):
        count, labels, stats, centers = cv2.connectedComponentsWithStats((plane > level).astype(np.uint8))
        fits = [i for i in range(1, count) if 8 <= stats[i, 2] <= 40 and 28 <= stats[i, 3] <= 52]
        if fits:                                        # เอาชิ้นที่อยู่กลางกรอบที่สุด
            i = min(fits, key=lambda n: abs(centers[n][0] - 30) + abs(centers[n][1] - 32))
            x, y, w, h = stats[i, :4]
            glyph = (labels[y:y + h, x:x + w] == i).astype(np.uint8) * 255
            yield cv2.resize(glyph, (16, 20), interpolation=cv2.INTER_AREA)


def _count_dots(bgr):
    """นับจุดที่สว่าง: เอาเฉพาะจุดเล็ก ๆ ที่เด่นกว่ารอบข้าง ไม่นับฉากหลังสว่าง"""
    strip = cv2.cvtColor(bgr[108:126], cv2.COLOR_BGR2GRAY)
    lift = cv2.morphologyEx(strip, cv2.MORPH_TOPHAT, np.ones((15, 15), np.uint8))
    stats = cv2.connectedComponentsWithStats(((strip > 120) & (lift > 45)).astype(np.uint8))[2]
    return sum(1 for _, _, w, h, area in stats[1:] if 3 <= w <= 14 and 3 <= h <= 14 and area >= 0.55 * w * h)


def _has_frame(box):
    """มีเส้นกรอบบนและล่างไหม: เกมใช้กรอบสีขาวอมเทา หรือสีทอง"""
    hsv = cv2.cvtColor(box, cv2.COLOR_BGR2HSV)
    edge = np.concatenate([hsv[:6].reshape(-1, 3), hsv[-6:].reshape(-1, 3)])
    gold = (edge[:, 0] > 12) & (edge[:, 0] < 38) & (edge[:, 1] > 70) & (edge[:, 2] > 110)
    if gold.mean() >= 0.12:
        return True
    value = hsv[..., 2].astype(np.int16)                  # สีอื่น: เส้นต้องสว่างกว่าพื้นในกล่องชัด ๆ
    floor = np.median(value[12:-12, 12:-12]) + 60
    return min((value[:6] > floor).mean(), (value[-6:] > floor).mean()) >= 0.08


def read_number(img):
    """img = กลางหน้าต่าง (สเกล 1080p, 120x132 เริ่มที่ x=กลางจอ-60, y=528)
    คืน (เลข, จำนวนจุดที่สว่างแล้ว) ถ้าไม่เจอคืน None"""
    bgr = img[..., :3]
    if not _has_frame(bgr[5:102, 6:104]):
        return None
    best, score = None, 0.75
    for glyph in _glyphs(bgr):
        for c, template in DIGITS.items():
            value = cv2.matchTemplate(glyph, template, cv2.TM_CCOEFF_NORMED)[0, 0]
            if value > score:
                best, score = c, value
    return (best, _count_dots(bgr)) if best else None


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
    หากรอบของตัวเลขเอง คืน (เลข, จำนวนจุด) หรือ None"""
    bgr = img[..., :3]
    height, width = bgr.shape[:2]
    screen = height / 0.7
    left, right = round(width / 2 - 0.16 * screen), round(width / 2 + 0.16 * screen)
    top, bottom = round(0.18 * screen), round(0.52 * screen)
    shrink = min(1.0, NORM / screen)
    area = cv2.resize(bgr[top:bottom, left:right], None, fx=shrink, fy=shrink, interpolation=cv2.INTER_AREA)
    view = screen * shrink
    hsv = cv2.cvtColor(area, cv2.COLOR_BGR2HSV)
    thin = cv2.morphologyEx(hsv[..., 2], cv2.MORPH_TOPHAT, np.ones((7, 7), np.uint8))   # เส้นสว่างบาง ๆ
    gold = cv2.inRange(hsv, (12, 60, 100), (38, 255, 255))
    lines = gold | cv2.threshold(thin, 45, 255, cv2.THRESH_BINARY)[1]
    if cv2.countNonZero(lines) < 0.15 * view:
        return None

    def read_at(x, y, k):
        """x, y = มุมภาพ 120x132 ที่ read_number ใช้ (พิกัดภาพจริง), k = ขนาดเทียบกับ 1080p ของกรอบ"""
        x0, y0 = round(x), round(y)
        x1, y1 = x0 + round(120 * k), y0 + round(132 * k)
        if x0 >= 0 and y0 >= 0 and x1 <= width and y1 <= height:
            return read_number(cv2.resize(bgr[y0:y1, x0:x1], (120, 132)))
        return None

    # วิธีหลัก: หาเส้นกรอบที่เป็นสี่เหลี่ยมจัตุรัสมุมมน (เส้นอื่นในแผง เช่น หลอดเวลา จะไม่ผ่าน)
    low, high = 95 * 0.6 * view / 1080, 95 * 1.9 * view / 1080
    for contour in cv2.findContours(lines, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)[0]:
        x, y, w, h = cv2.boundingRect(contour)
        if low <= w <= high and 0.9 <= w / h <= 1.1 and cv2.contourArea(cv2.convexHull(contour)) > 0.8 * w * h:
            k = w / shrink / 95
            found = read_at(x / shrink + left - 12 * k, y / shrink + top - 5 * k, k)
            if found:
                return found

    # วิธีสำรองสำหรับกรอบสีทองที่เส้นขาดหรือปนกับฉากหลัง: เทียบกับภาพต้นแบบกรอบ
    if cv2.countNonZero(gold) < 0.15 * view:
        return None
    gold = cv2.GaussianBlur(gold, (5, 5), 1)

    def search(steps):
        matches = []                                        # (คะแนน, ขั้น, x, y)
        for step in steps:
            template = _frame(96 * step * view / 1080)
            if template.shape[0] >= min(gold.shape):
                break
            _, score, _, (x, y) = cv2.minMaxLoc(cv2.matchTemplate(gold, template, cv2.TM_CCOEFF_NORMED))
            if score > 0.25:
                matches.append((score, step, x, y))
        for _, step, x, y in sorted(matches, reverse=True)[:8]:    # ลองจากที่เหมือนที่สุด
            k = step * screen / 1080                               # กลับเป็นพิกัดภาพจริง
            found = read_at(x / shrink + left + (8 - 12) * k, y / shrink + top + (8 - 5) * k, k)
            if found:
                _hit[:] = [step]
                return found
        return None

    near = [v for v in _STEPS if _hit and abs(v - _hit[0]) < 0.04]
    return (search(near) if near else None) or search(_STEPS)


class Solver:
    def __init__(self):
        self.reset()

    def reset(self):
        self.digit = self.sent = None
        self.dots = self.sent_dots = 0
        self.since = self.dots_since = self.when = self.seen = 0.0

    def miss(self, now):
        """เฟรมนี้อ่านไม่เจอ: ล้างค่าเมื่อหายไปนานจริง ๆ เท่านั้น"""
        if now - self.seen > MISS:
            self.reset()

    def update(self, found, now):
        """คืนเลขที่ต้องกดตอนนี้ หรือ None (จับเวลาจากตัวเลข จุดเป็นแค่ตัวช่วย)"""
        digit, dots = found
        self.seen = now
        if digit != self.digit:                     # เลขใหม่ เริ่มจับเวลาใหม่
            self.digit, self.since = digit, now
            self.dots, self.dots_since = dots, now
            return None
        if dots != self.dots:
            self.dots, self.dots_since = dots, now
        if now - self.since < KEY_DELAY:
            return None
        if self.sent == digit and now - self.when < RETRY:
            moved = dots > self.sent_dots and now - self.dots_since >= KEY_DELAY
            if not moved:
                return None
        self.sent, self.sent_dots, self.when = digit, dots, now
        return digit
