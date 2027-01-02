"""ออโต้กด Q และตกปลาหน้า F6 พร้อมขายปลาอัตโนมัติ (SOISOI)"""
import base64
import ctypes
import math
import time

import cv2
import numpy as np

import fish_bot as fb
import herb_helper as hh

COOLDOWN = 0.1      # เว้นระหว่างกดขณะสัญลักษณ์ยังอยู่
FULL = 0.97         # ขายเมื่อแถบกระเป๋าเต็มถึงสัดส่วนนี้


def _load(text):
    return cv2.imdecode(np.frombuffer(base64.b64decode(text), np.uint8), 0)


TITLE = _load("iVBORw0KGgoAAAANSUhEUgAAAFQAAAAUCAAAAAA2WEVxAAAEKElEQVQ4EYXBe0iVZxwH8O/vec7xZNZKne/R4nhOrhvKYBMzVhRR2wom5cYQoiB0MiiayxWeY2lej62W6fbPosu5UIy2mvrqCkZQo6gpmkhjIxcrzQzJruumnvd9fuPNlv6lnw9pGI/AsBAAxuQIDIDAAAgWBkAaxiMwLIIBxuQIYIDAAAgWBkAaXmIJBuM1jtucartxqAcTE4D6bG1L2CBTMhijSIPFvjahsx2MMcm+N6Nx4RtMRm7Moee6OfViN4ExijRY5P75p4IgAAyLMKPsNr/nt1pMjIWpbVh1/lxBXKhBgsCwkAaLrHPrARAAhoWUpPw1Tw5exsQYLJOSbjvKY0PNDALDQhry0q4dpXpPY3DZuiQ53HbCLFyI+z9cSi2e3hTOS7sa5u2uq4GonJXTzJ7AdV60fjYNnTkhTQgza+XjQP8293ndXRYbTFlMzxtPj9gBkIaSzA4/6j1NgZLMETPGPHvaFy/ttyqSfPZjzd6lbTXYP+93/+Y1GJH2gapI+awhY0rnca+xrw+56wYr+g+kNAVdZbHB5SmIflBzTQEgJ0oy2/agLqXpyPL+HvvmFT077EM564e/htcR0EuXXKqR33paK+vndu9avMURvl1sP3VSTYvflRC5V746+27VnVp3Q8ize2b43NNlW23BZgJATpRktO1FXUrTwZmr06fNjr6xjZGV/7w+4hPHWnYu6qyg75Lb/albXFfCpQmNDWULIo9ajz97dzE9asnJHqi8U+dpDM+uiA228KLtUaFGSQxywresrRq1KfrP3jSKCHmz0KSs3JEDhnfqYb00s6Na1nraq/M/evz9oM/ZcjRx0zvRtr+qn5oCZt7Hd6v6a92/HEqujAvolF4UFdJBADlRmnGzKL48qeH6l+LIuY3ZNwoVZeVF9lIxjum73uv96i3vjCt+f2r73sTdzqbAjH+nfrrWaPhAVfUbn2cP+Hvr5l6uebvYEWpGepEjqBMA0pCzgW6R+8XBSKF54Zoru6dAyaz8oX3KG9Nxcsk648F0B3X46zyte1wVCY0XfeiOn2OEchKNgeoPP3ly9qdN70cGHLMe7vmT0oscQZ0AkIYpW5dKqPOHeUeG6O3KvlnAIivXrOnbOe/Fj12FLjzuWNHl3z+/tdpV6tT/2DJTiuFfjySvsj88s/CLNx747xWlSvGsJSyQXuQI6gSANLCK85g9z1iqOK1veIQIr7jQZ0q37I2QTTHDIg1bzJzIPyMMC2HB4H1pztLMv4dNG8AYRRqYAIJQIJACE2MMw66Y8RoBwiQlGBaChQUpYgYTXiGNGABBCSYQQ4EJY4QSigXGUYKFIlgIFhasJDOY8AppIMPGBAFTsBIAGGOEIsYYYkAYAjYDFoKSYLzEGEMaLMQEiyJMisAYhwkWBuF/pMFCGMWYHIExsf8AWKHB5MjwkgQAAAAASUVORK5CYII=")
SELL = _load("iVBORw0KGgoAAAANSUhEUgAAAGwAAAAUCAAAAABNfIe9AAAFhElEQVRIDZ3Bf1DX9R0H8Ofz/f588RcZhS0hlGx87SvZ1lYdc11+heIrK4GQEJm3czpztTS/ftmd7W7IF912t6lfsQSBjLssMtQGc7db8f36g7Gfd9v6gjdZKQoxcIk/SvKb+P1+3q/59TvzuvOP6vGgE1+SOKZ/eA4Q4nOjE18O1YLCc5tPU/D50YkvjhAY3va9u4eGdxKE4LMouCE6AQjxhRCC5FxOFvv8WwQh+CwKbohOQGDZSKAoI1CGAGhdBrWNGmywIQqMJUUJwIqJMvqelSc7bG2fuGQcNpShkDpmFAXQBgKIY0zjKiuGBDoBQ5CCOAocY4qG0DFFMQRQg/U0FAUQQoFQhLCWPgAgsrMXWgBDAXEFRRtbG4GiaJs2ievoBJWN5ItTz8WM3H3skoMmZYo+YX1ijb8oamIEqIFfcFffrPcua2RMgjlpDHUUlg1AZNIlZ58BISBETeujyjqujDimnVAGzuP6zvNnCRBxzBLH0m9c2Bd+amazyz0xeqJpVB4qmnz2pQdymnufzGnuJWpQjZI5KdZo7y7H911W5A/7o4/M7fjO7WZw5ynfbc0lMyKdb42p582W2F0rLtefnbdgf6exlqc3nlIL5yRjtKMDABHH7MtqTua8fzSsya6brd/Nua9z18zV5m05VOJuDC92N4QV/PiZrBv7++jcew8dKH7/o/m3v/w3T+nY0F9cOSd/Wfh469l7v5oRaoFfV81YZTcMGE9RewjizQz857v5fX9UeVP2dSgAIgCzlLEeXNa5e1V2XY+SGav7X5z9bFcL1CJ3Y3ixuyGs4IdftA07wze6EZCSgn2h+aXHthjHmoytE5/p28qbnk+qHa7Gqyscdf1GeYragxRvxubYTyKbLuhZK4/XagCTfFNeZhaRWonaD57LrutRSK8crE323RL8d1+5uylc7m4MK/jhF7Gm3ZTmiVQTxrPwzWBB6aHdsL3Z2/9VPfFXI9byb9YfXT9+LF1Hfn2QnsL2IMU7bUvK6vcCRNq6/oAGMMV362t0Avmlv98va1x1R5R9h/e/W2XBY9bgxnJ3Y3e5uzGs4IdfleWOi4k5XUUgv+g3QU/p4VbY3pkvHSmb19KlS3MbumumjzQmrcD2AU9hexDwZtSmPPOnFiXpvuEAAcgtNw/QKWpx3hsH8aN76nsU0ioHa+987oNtsViFe0f34tz6HqM2wP/wkvf3HI/+HFWE5D/RFpxfdqAVxjtre+99T73TpFc5t7+7fkL9gK6Y+2qXp7i9A1yb8cLkp3saLTPVNxwgEpgFVVKw54Csdu3oUUirHHhh9rNH6o1e+mBTd/mjrx/G1MpPflqRuyMs3MAqQjzFbSFPWWgPjNfVEJ78Y70p7emRTVE/NsZkSe7uzkef/HMzHOtSN6u1ZzZF9VTfcIBIYJY4vr7y2CupP4huPSNIrxzakuHDa//8Vll026mcZad2fVj27c5Xihb8tSVptIZVhHiK20KeRaFWiNdVfwTL7u/6Wureg8of9Qsr8vYG8xddDB1+6InhX5i1ruDvkOIbDhAJzFLGsTBvgoz+9m3LRlrlUEAKCidY8tGbXSpWkZcEHN3xccpKlz697YdSRYinuC3kWRRqhXidTd18eInjQtthxWqsVyjP3dtR8NjR+8fJaPM7jszl6Qzv8Q0HiAQ6AZLTMRgVLSDiJPUrI+dtaGOrzHFDEdHGvuPmkTPE/wkA4ioKEgREHAHoTPbHADA9uT9mRNtIoBNx41UE1wmSPyZAQ2gKogpCWlFcIwCIqyhIEBBxxBUTGBEAtJNiAIRIoBOACCnEpwihgg1t01g2rhDGNHEjhCCOEFxjNGyFOAFxHZ0AhAILNq6hoQgJwGhBnIgS4kYIQRwh+BQhuIoQXPc/az1uf0bSUOgAAAAASUVORK5CYII=")


def _arc(radius):
    """แม่แบบครึ่งวงบน (ครึ่งล่างมักโดนตัวละครบัง)"""
    size = radius * 2 + 9
    kernel = np.zeros((size, size), np.float32)
    cv2.ellipse(kernel, (size // 2, size // 2), (radius, radius), 0, 180, 360, 1.0, 3)
    return kernel / kernel.sum()

ARCS = {r: _arc(r) for r in range(27, 52, 3)}   # รัศมีที่ภาพย่อครึ่งหนึ่ง


def _cover(xs, ys, cx, cy, r):
    """สัดส่วนครึ่งวงบนรัศมี r ที่มีเส้นอยู่ และระยะของทุกจุดจากจุดศูนย์กลาง"""
    d = np.hypot(xs - cx, ys - cy)
    on = (np.abs(d - r) <= 2.5) & (ys <= cy)
    angle = np.arctan2(cy - ys[on], xs[on] - cx)
    return len(np.unique(np.minimum((angle * 18 / math.pi).astype(int), 17))) / 18, d


def ring(img):
    """มีสัญลักษณ์วงซ้อนสองชั้นสีส้มรอบหัวไหม (img = x460-1460, y150-700)"""
    bgr = img[..., :3].astype(np.int16)
    warm = np.clip(bgr[..., 2] - bgr[..., 0] + 128, 0, 255).astype(np.uint8)
    # เอาเฉพาะเส้นบางที่อุ่นกว่าพื้นรอบ ๆ (เส้นจางบนฉากมืดก็ยังเจอ)
    line = cv2.morphologyEx(warm, cv2.MORPH_TOPHAT, np.ones((11, 11), np.uint8))
    mask = ((line > 10) & (warm > 80)).astype(np.uint8) * 255
    small = (cv2.resize(mask, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA) > 60).astype(np.uint8)
    if cv2.countNonZero(small) < 100:
        return False
    ys, xs = np.nonzero(small)
    thick = cv2.dilate(small, np.ones((3, 3), np.uint8)).astype(np.float32)
    for r, kernel in ARCS.items():
        score = cv2.filter2D(thick, -1, kernel, borderType=cv2.BORDER_CONSTANT)
        for _ in range(3):
            _, best, _, (cx, cy) = cv2.minMaxLoc(score)
            if best < 0.6:
                break
            cv2.circle(score, (cx, cy), 12, 0, -1)
            if _cover(xs, ys, cx, cy, r)[0] < 0.8:
                continue
            # ต้องมีอีกชั้นที่ใช้จุดศูนย์กลางเดียวกัน
            second, q = max((_cover(xs, ys, cx, cy, q)[0], q)
                            for low, high in ((1.25, 1.5), (0.66, 0.8))
                            for q in range(int(r * low), int(r * high) + 1))
            big, little = max(r, q), min(r, q)
            if second < 0.55 or big > 55:
                continue
            d = np.hypot(xs - cx, ys - cy)
            outside = ((d > big * 1.2) & (d < big * 1.5) & (ys <= cy)).sum() / (math.pi * big * big * (1.5**2 - 1.2**2) / 2)
            core = (d < little * 0.6).sum() / (math.pi * (little * 0.6) ** 2)
            if outside < 0.04 and core < 0.05:
                return True
    return False


def panel(img, h):
    """หาแถบมินิเกมและปุ่มทองเองในภาพกลางจอ (h = ความสูงจอ) ขนาดหน้าต่างเท่าไรก็ได้
    คืน ((ขอบเขียวซ้าย, ขอบเขียวขวา, เข็ม) หรือ None, จุดกลางปุ่มทองสว่าง หรือ None)"""
    b, g, r = (img[..., i].astype(np.int16) for i in range(3))
    green = (g - r > 40) & (g > 80) & (b > 60)
    gold = (r > 170) & (g > 140) & (b < 130)
    dark = np.maximum(np.maximum(r, g), b) < 80

    button = None
    count, _, stats, _ = cv2.connectedComponentsWithStats(gold.astype(np.uint8))
    for x, y, bw, bh, area in sorted(stats[1:count].tolist(), key=lambda v: -v[4]):
        if bw >= 0.18 * h and 0.022 * h <= bh <= 0.075 * h and bw >= 5 * bh and area >= 0.7 * bw * bh:
            button = x + bw // 2, y + bh // 2
            break

    count, _, stats, _ = cv2.connectedComponentsWithStats(green.astype(np.uint8))
    for x, y, bw, bh, area in sorted(stats[1:count].tolist(), key=lambda v: -v[4]):
        if not (0.018 * h <= bh <= 0.06 * h and 0.008 * h <= bw <= 0.4 * h and area >= 0.8 * bw * bh):
            continue
        rows = slice(y + 2, y + bh - 2)
        left, right = max(0, x - int(0.45 * h)), min(img.shape[1], x + bw + int(0.45 * h))
        needle = np.flatnonzero(gold[rows, left:right].mean(axis=0) > 0.8) + left
        if not 0 < needle.size <= max(3, 0.012 * h) or needle[-1] - needle[0] > 0.012 * h:
            continue                                    # ต้องมีเข็มทองเส้นเดียว
        x0, x1 = min(x, needle[0]), max(x + bw, needle[-1] + 1)
        if (green | gold | dark)[rows, x0:x1].mean() < 0.85:      # พื้นรางต้องมืด
            continue
        columns = np.flatnonzero(green[rows, x:x + bw].mean(axis=0) > 0.7) + x
        if 0 <= needle[0] - (x + bw) <= 3 or 0 <= x - needle[-1] <= 4:   # เข็มบังขอบแถบอยู่
            columns = np.append(columns, needle)
        # เข็มอยู่กลางแถบ แถบจะถูกผ่าเป็นสองชิ้น ต่อกลับเข้าด้วยกัน
        for ox, oy, ow, oh, _a in stats[1:count].tolist():
            gap = max(ox - (x + bw), x - (ox + ow))
            if abs(oy - y) <= 3 and abs(oh - bh) <= 4 and 0 <= gap <= 0.014 * h:
                columns = np.append(columns, (ox, ox + ow - 1))
        if columns.size:
            return (int(columns.min()), int(columns.max()), float(needle.mean())), button
    return None, button


def bag(img):
    """img = x1000-1420, y80-900 คืน (ความเต็มของกระเป๋า, จุดปุ่มขาย) หรือ None"""
    gray = cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2GRAY)
    _, score, _, (_tx, ty) = cv2.minMaxLoc(cv2.matchTemplate(gray, TITLE, cv2.TM_CCOEFF_NORMED))
    if score < 0.7:
        return None
    row = img[ty + 26:ty + 37, 37:353].astype(np.int16)
    yellow = (row[..., 2] > 130) & (row[..., 1] > 100) & (row[..., 0] < 110)
    _, score, _, (sx, sy) = cv2.minMaxLoc(cv2.matchTemplate(gray, SELL, cv2.TM_CCOEFF_NORMED))
    spot = (sx + SELL.shape[1] // 2, sy + SELL.shape[0] // 2) if score >= 0.7 else None
    return float(yellow.any(axis=0).mean()), spot


def _grab(screen, x, y, s, left, top, width, height):
    shot = np.asarray(screen.grab({"left": round(x + left * s), "top": round(y + top * s),
                                   "width": round(width * s), "height": round(height * s)}))
    return shot if s == 1 else cv2.resize(shot, (width, height))


class AutoQ:
    def __init__(self):
        self.ready = 0.0

    def step(self, screen, user32, x, y, w, h):
        now, s = time.monotonic(), h / 1080
        if now < self.ready or not ring(_grab(screen, x + w / 2, y, s, -500, 150, 1000, 550)):
            return None
        hh.press(user32, 0x10)
        self.ready = now + COOLDOWN
        return "q", "กด Q ป้องกัน"


def _click(user32, x, y):
    user32.SetCursorPos(round(x), round(y))
    time.sleep(0.02)
    for flags in (0x0002, 0x0004):
        event = hh.INPUT(0, hh.INPUTUNION(mi=hh.MOUSEINPUT(0, 0, 0, flags, 0, 0)))
        user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(hh.INPUT))
        time.sleep(0.04)


class PanelFisher:
    def __init__(self):
        self.reset()

    def reset(self):
        self.fisher = fb.Fisher()
        self.last_bar = self.next_cast = self.next_bag = self.pressed_at = 0.0
        self.use_mouse, self.last, self.seen_bar = False, None, False

    def step(self, screen, user32, x, y, w, h):
        now, s, mid = time.monotonic(), h / 1080, x + w / 2
        left, top = round(mid - 0.7 * h), round(y + 0.08 * h)
        shot = np.asarray(screen.grab({"left": left, "top": top,
                                       "width": round(0.85 * h), "height": round(0.84 * h)}))
        bar, button = panel(shot, h)
        if bar:
            self.last_bar = now
            start, end, needle = bar
            ahead = needle                              # เผื่อเวลาที่จอและเกมช้ากว่าจริง
            if self.last and 0 < now - self.last[0] < 0.15:
                ahead += (needle - self.last[1]) / (now - self.last[0]) * 0.03
            self.last = now, needle
            if self.fisher.pressed and now - self.pressed_at > 0.45:    # กดแล้วเกมไม่รับ: ลองอีกวิธี
                self.fisher.pressed = False
                self.use_mouse = not self.use_mouse
            if self.fisher.update((start, end, ahead), now):
                self.pressed_at = now
                if self.use_mouse and button:
                    _click(user32, left + button[0], top + button[1])
                    return "f6", "ตกปลา F6: คลิกปุ่มดึงเบ็ด"
                hh.press(user32, 0x39)
                return "f6", "ตกปลา F6: กด Space ดึงเบ็ด"
            if not self.seen_bar:
                self.seen_bar = True
                return "log", "ตกปลา F6: เจอแถบแล้ว รอจังหวะ"
            return None
        self.fisher.update(None, now)
        if now - self.last_bar > 0.4:
            self.seen_bar, self.last = False, None
        if now >= self.next_bag:
            self.next_bag = now + 3
            info = bag(_grab(screen, mid, y, s, 40, 80, 420, 820))
            if info and info[0] >= FULL and info[1]:
                _click(user32, mid + (40 + info[1][0]) * s, y + (80 + info[1][1]) * s)
                self.next_bag, self.next_cast = now + 15, now + 3
                return "log", "กระเป๋าเต็ม: กดขายปลาทั้งหมด"
        if button and now - self.last_bar > 2.5 and now >= self.next_cast:
            hh.press(user32, 0x39)
            self.next_cast = now + 3
            return "log", "ตกปลา F6: เริ่มเหวี่ยงเบ็ด"
        return None
