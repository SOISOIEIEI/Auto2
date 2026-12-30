"""เก็บรากแมนเดรก: กด F ที่ต้น แล้วกด W A S D ตามลำดับในหน้าต่าง (พัฒนาโดย SOISOI)"""
import base64

import cv2
import numpy as np

KEY_DELAY = 0.30     # เว้นระหว่างปุ่มกี่วินาที: ถ้ากดพลาดให้เพิ่ม
RETRY = 0.6          # กดแล้วเกมไม่รับภายในเวลานี้ กดซ้ำ
SCAN = {"W": 0x11, "A": 0x1E, "S": 0x1F, "D": 0x20}
ATLAS = cv2.imdecode(np.frombuffer(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAEAAAAAUCAAAAAAYHWTjAAADFklEQVQ4EUXBUWhVZQAA4O+nhEVJ5UMEm5HZffDBB71XcxJBZNFEIaV7SXpYUZ0jymZu9pAhRAYRqcOzDM9Bkz0J9ypK5haURQgqdpeRD8qagYw96INBi4wSTueYru8LfQkqk0p9CcFtU+b7X7OOVkMhN6s2jnCzA5VJvy+54mYHQembZ323yn/WjeiYg3/+4lhvtW3WeI3QeXqBrmu35Nce1Xl6Qde00plufx/aqLS/Ps/GL9m/Bq2GKCWLVdvIYsETVwTe+1BgohKUhuL7aDUULnXOtWh6hs76EDPTi6KULEYaEWeBXCDpE5jYt1epWV97QquhkCMo1Zuc2n4+ShFnpBFxFsgFkj5PnfdL/5hSsz5/yrX39yNHUHpkMdcvilKyWKFdpRYYX/rWAZMLrR4zsWVM4fWdw8mfDA0gx7FdZ8yKUrJYoV2lFhjtSbbIObXq+SOvjCnsHlh59u0hewaRK3x/Va87opQsVmhXqQVGe4b75UdeFvqS1WMKe7auPNs15afBb9n8xhKlfX78XClKyWKFdhWB0Z72i2sP9SdCX7LwVzy9+8o7011TDAzhpcYGt1067vBFopQsVmhXEXjtkEpy74nEsu4kKGzd02jpmuLktstYvOFddxxuHhelZLFCu4qAXCUZ+/n4Q/2SgCc/Xn/wgod3otFS+hSblS4c3BeliDO0qwjIVY4eGJ6o9C+/fz3qTXc1Wu4aeeZxpRCliDO0qwiYXLjpszUn92068GZlEvXmxUmFzuV2fXTDcueVtq20DiFKEWdoV6kFJH0EciqTPDjYO3BUod6k+9xzO6433JEjRCnijDRCLSDpI5BTmWTF2aEBpXqT7nO5VsMdOUKUIs5II+IsYG+/qceYeeC3JVdZcXZoQKneZMORf3y19bLS3M5LZqYXRSlZTJQizgI+2GH1GKM9w/10Lv0iG/xDod7Esh/Q5eYN8+r73WhtFKVksWobWSwo5F74mtGeZAs5tn9yi3teHVGY6ZiDY71G1pnpPabaNmu8RlDIBYz2DPeTKzRadJ9RCs26uwJys2rj+BfX/CkeXDjaQwAAAABJRU5ErkJggg=="), np.uint8), 0)
LETTERS = {c: ATLAS[:, i * 16:(i + 1) * 16] for i, c in enumerate("WASD")}


def read_keys(img, letters=None):
    """img = แถวปุ่ม (สเกล 1080p, 520x75 กึ่งกลางจอ)
    คืน (ลำดับตัวอักษร, จำนวนที่กดแล้ว) ถ้าไม่เจอหน้าต่างคืน None"""
    letters = letters or LETTERS
    bright = (cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2GRAY) > 135).astype(np.uint8) * 255
    count, _, stats, _ = cv2.connectedComponentsWithStats(bright)
    boxes = sorted(tuple(int(v) for v in stats[i][:4]) for i in range(1, count)
                   if 13 <= stats[i][3] <= 28 and 7 <= stats[i][2] <= 32)
    if not 3 <= len(boxes) <= 8:
        return None
    centers = [x + w / 2 for x, _, w, _ in boxes]
    if not all(52 <= b - a <= 78 for a, b in zip(centers, centers[1:])):
        return None
    if abs((centers[0] + centers[-1]) / 2 - img.shape[1] / 2) > 20:      # ปุ่มต้องอยู่กึ่งกลาง
        return None
    keys, done = "", 0
    for x, y, w, h in boxes:
        glyph = cv2.resize(bright[y:y + h, x:x + w], (16, 20), interpolation=cv2.INTER_AREA)
        scores = {c: cv2.matchTemplate(glyph, t, cv2.TM_CCOEFF_NORMED)[0, 0] for c, t in letters.items()}
        best = max(scores, key=scores.get)
        if scores[best] < 0.65:
            return None
        pixels = img[y:y + h, x:x + w][bright[y:y + h, x:x + w] > 0]
        if int(pixels[:, 1].mean()) - int(pixels[:, 2].mean()) > 25:     # สีเขียว = กดผ่านแล้ว
            done += 1
        keys += best
    return keys, done


class Solver:
    """ตัดสินใจว่าจะกดปุ่มไหน ทีละตัว"""

    def __init__(self, delay=None):
        self.delay = delay or (lambda: KEY_DELAY)
        self.reset()

    def reset(self):
        self.last, self.sent, self.when = None, None, 0.0

    def update(self, found, now):
        """คืนตัวอักษรที่ต้องกดตอนนี้ หรือ None"""
        stable, self.last = found == self.last, found
        keys, done = found
        if not stable or done >= len(keys):         # รอให้อ่านได้ตรงกันสองเฟรมก่อน
            return None
        if now - self.when < (RETRY if self.sent == found else self.delay()):
            return None
        self.sent, self.when = found, now
        return keys[done]
