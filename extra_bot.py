"""ออโต้กด Q และตกปลาหน้า F6 พร้อมขายปลาอัตโนมัติ (SOISOI)"""
import base64
import ctypes
import time

import cv2
import numpy as np

import fish_bot as fb
import herb_helper as hh

COOLDOWN = 0.8      # พักหลังกด Q
FULL = 0.97         # ขายเมื่อแถบกระเป๋าเต็มถึงสัดส่วนนี้


def _load(text):
    return cv2.imdecode(np.frombuffer(base64.b64decode(text), np.uint8), 0)


TITLE = _load("iVBORw0KGgoAAAANSUhEUgAAAFQAAAAUCAAAAAA2WEVxAAAEKElEQVQ4EYXBe0iVZxwH8O/vec7xZNZKne/R4nhOrhvKYBMzVhRR2wom5cYQoiB0MiiayxWeY2lej62W6fbPosu5UIy2mvrqCkZQo6gpmkhjIxcrzQzJruumnvd9fuPNlv6lnw9pGI/AsBAAxuQIDIDAAAgWBkAaxiMwLIIBxuQIYIDAAAgWBkAaXmIJBuM1jtucartxqAcTE4D6bG1L2CBTMhijSIPFvjahsx2MMcm+N6Nx4RtMRm7Moee6OfViN4ExijRY5P75p4IgAAyLMKPsNr/nt1pMjIWpbVh1/lxBXKhBgsCwkAaLrHPrARAAhoWUpPw1Tw5exsQYLJOSbjvKY0PNDALDQhry0q4dpXpPY3DZuiQ53HbCLFyI+z9cSi2e3hTOS7sa5u2uq4GonJXTzJ7AdV60fjYNnTkhTQgza+XjQP8293ndXRYbTFlMzxtPj9gBkIaSzA4/6j1NgZLMETPGPHvaFy/ttyqSfPZjzd6lbTXYP+93/+Y1GJH2gapI+awhY0rnca+xrw+56wYr+g+kNAVdZbHB5SmIflBzTQEgJ0oy2/agLqXpyPL+HvvmFT077EM564e/htcR0EuXXKqR33paK+vndu9avMURvl1sP3VSTYvflRC5V746+27VnVp3Q8ize2b43NNlW23BZgJATpRktO1FXUrTwZmr06fNjr6xjZGV/7w+4hPHWnYu6qyg75Lb/albXFfCpQmNDWULIo9ajz97dzE9asnJHqi8U+dpDM+uiA228KLtUaFGSQxywresrRq1KfrP3jSKCHmz0KSs3JEDhnfqYb00s6Na1nraq/M/evz9oM/ZcjRx0zvRtr+qn5oCZt7Hd6v6a92/HEqujAvolF4UFdJBADlRmnGzKL48qeH6l+LIuY3ZNwoVZeVF9lIxjum73uv96i3vjCt+f2r73sTdzqbAjH+nfrrWaPhAVfUbn2cP+Hvr5l6uebvYEWpGepEjqBMA0pCzgW6R+8XBSKF54Zoru6dAyaz8oX3KG9Nxcsk648F0B3X46zyte1wVCY0XfeiOn2OEchKNgeoPP3ly9qdN70cGHLMe7vmT0oscQZ0AkIYpW5dKqPOHeUeG6O3KvlnAIivXrOnbOe/Fj12FLjzuWNHl3z+/tdpV6tT/2DJTiuFfjySvsj88s/CLNx747xWlSvGsJSyQXuQI6gSANLCK85g9z1iqOK1veIQIr7jQZ0q37I2QTTHDIg1bzJzIPyMMC2HB4H1pztLMv4dNG8AYRRqYAIJQIJACE2MMw66Y8RoBwiQlGBaChQUpYgYTXiGNGABBCSYQQ4EJY4QSigXGUYKFIlgIFhasJDOY8AppIMPGBAFTsBIAGGOEIsYYYkAYAjYDFoKSYLzEGEMaLMQEiyJMisAYhwkWBuF/pMFCGMWYHIExsf8AWKHB5MjwkgQAAAAASUVORK5CYII=")
SELL = _load("iVBORw0KGgoAAAANSUhEUgAAAGwAAAAUCAAAAABNfIe9AAAFhElEQVRIDZ3Bf1DX9R0H8Ofz/f588RcZhS0hlGx87SvZ1lYdc11+heIrK4GQEJm3czpztTS/ftmd7W7IF912t6lfsQSBjLssMtQGc7db8f36g7Gfd9v6gjdZKQoxcIk/SvKb+P1+3q/59TvzuvOP6vGgE1+SOKZ/eA4Q4nOjE18O1YLCc5tPU/D50YkvjhAY3va9u4eGdxKE4LMouCE6AQjxhRCC5FxOFvv8WwQh+CwKbohOQGDZSKAoI1CGAGhdBrWNGmywIQqMJUUJwIqJMvqelSc7bG2fuGQcNpShkDpmFAXQBgKIY0zjKiuGBDoBQ5CCOAocY4qG0DFFMQRQg/U0FAUQQoFQhLCWPgAgsrMXWgBDAXEFRRtbG4GiaJs2ievoBJWN5ItTz8WM3H3skoMmZYo+YX1ijb8oamIEqIFfcFffrPcua2RMgjlpDHUUlg1AZNIlZ58BISBETeujyjqujDimnVAGzuP6zvNnCRBxzBLH0m9c2Bd+amazyz0xeqJpVB4qmnz2pQdymnufzGnuJWpQjZI5KdZo7y7H911W5A/7o4/M7fjO7WZw5ynfbc0lMyKdb42p582W2F0rLtefnbdgf6exlqc3nlIL5yRjtKMDABHH7MtqTua8fzSsya6brd/Nua9z18zV5m05VOJuDC92N4QV/PiZrBv7++jcew8dKH7/o/m3v/w3T+nY0F9cOSd/Wfh469l7v5oRaoFfV81YZTcMGE9RewjizQz857v5fX9UeVP2dSgAIgCzlLEeXNa5e1V2XY+SGav7X5z9bFcL1CJ3Y3ixuyGs4IdftA07wze6EZCSgn2h+aXHthjHmoytE5/p28qbnk+qHa7Gqyscdf1GeYragxRvxubYTyKbLuhZK4/XagCTfFNeZhaRWonaD57LrutRSK8crE323RL8d1+5uylc7m4MK/jhF7Gm3ZTmiVQTxrPwzWBB6aHdsL3Z2/9VPfFXI9byb9YfXT9+LF1Hfn2QnsL2IMU7bUvK6vcCRNq6/oAGMMV362t0Avmlv98va1x1R5R9h/e/W2XBY9bgxnJ3Y3e5uzGs4IdfleWOi4k5XUUgv+g3QU/p4VbY3pkvHSmb19KlS3MbumumjzQmrcD2AU9hexDwZtSmPPOnFiXpvuEAAcgtNw/QKWpx3hsH8aN76nsU0ioHa+987oNtsViFe0f34tz6HqM2wP/wkvf3HI/+HFWE5D/RFpxfdqAVxjtre+99T73TpFc5t7+7fkL9gK6Y+2qXp7i9A1yb8cLkp3saLTPVNxwgEpgFVVKw54Csdu3oUUirHHhh9rNH6o1e+mBTd/mjrx/G1MpPflqRuyMs3MAqQjzFbSFPWWgPjNfVEJ78Y70p7emRTVE/NsZkSe7uzkef/HMzHOtSN6u1ZzZF9VTfcIBIYJY4vr7y2CupP4huPSNIrxzakuHDa//8Vll026mcZad2fVj27c5Xihb8tSVptIZVhHiK20KeRaFWiNdVfwTL7u/6Wureg8of9Qsr8vYG8xddDB1+6InhX5i1ruDvkOIbDhAJzFLGsTBvgoz+9m3LRlrlUEAKCidY8tGbXSpWkZcEHN3xccpKlz697YdSRYinuC3kWRRqhXidTd18eInjQtthxWqsVyjP3dtR8NjR+8fJaPM7jszl6Qzv8Q0HiAQ6AZLTMRgVLSDiJPUrI+dtaGOrzHFDEdHGvuPmkTPE/wkA4ioKEgREHAHoTPbHADA9uT9mRNtIoBNx41UE1wmSPyZAQ2gKogpCWlFcIwCIqyhIEBBxxBUTGBEAtJNiAIRIoBOACCnEpwihgg1t01g2rhDGNHEjhCCOEFxjNGyFOAFxHZ0AhAILNq6hoQgJwGhBnIgS4kYIQRwh+BQhuIoQXPc/az1uf0bSUOgAAAAASUVORK5CYII=")


def ring(img):
    """มีวงสัญลักษณ์ส้มรอบหัวไหม (img = x460-1460, y150-700)"""
    mask = cv2.inRange(cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2HSV), (10, 140, 210), (32, 255, 255))
    count, _, stats, _ = cv2.connectedComponentsWithStats(cv2.dilate(mask, np.ones((9, 9), np.uint8)))
    for x, y, w, h, _area in stats[1:count]:
        if 125 <= w <= 230 and 65 <= h <= 190:
            box = mask[y:y + h, x:x + w] > 0
            if (0.02 <= box.mean() <= 0.105 and box[h // 3:2 * h // 3, w // 3:2 * w // 3].mean() < 0.08
                    and box[:, :w // 4].any() and box[:, -(w // 4):].any()):
                return True
    return False


def _band(mask, need, height):
    start = None
    for row, ok in enumerate(list(mask.sum(axis=1) >= need) + [False]):
        if ok and start is None:
            start = row
        elif not ok and start is not None:
            if row - start >= height:
                return start, row
            start = None
    return None


def panel(img):
    """img = x530-1000, y100-600 คืน (แถบมินิเกมหรือ None, ปุ่มทองสว่างไหม)"""
    b, g, r = (img[..., i].astype(np.int16) for i in range(3))
    green = (g - r > 40) & (g > 80) & (b > 60)
    gold = (r > 170) & (g > 140) & (b < 130)
    bar, zone = None, _band(green, 30, 22)
    if zone:
        gx = np.flatnonzero(green[zone[0]:zone[1]].mean(axis=0) > 0.7)
        nx = np.flatnonzero(gold[zone[0]:zone[1]].mean(axis=0) > 0.8)
        if gx.size and 0 < nx.size <= 10 and 30 <= gx[-1] - gx[0] <= 320:
            bar = int(gx[0]), int(gx[-1]), float(nx.mean())
    return bar, _band(gold, 300, 25) is not None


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


class PanelFisher:
    def __init__(self):
        self.reset()

    def reset(self):
        self.fisher = fb.Fisher()
        self.last_bar = self.next_cast = self.next_bag = 0.0

    def step(self, screen, user32, x, y, w, h):
        now, s, mid = time.monotonic(), h / 1080, x + w / 2
        bar, button = panel(_grab(screen, mid, y, s, -430, 100, 470, 500))
        if bar:
            self.last_bar = now
            if self.fisher.update(bar, now):
                hh.press(user32, 0x39)
                return "f6", "ตกปลา F6: ดึงเบ็ด"
            return None
        self.fisher.update(None, now)
        if now >= self.next_bag:
            self.next_bag = now + 3
            info = bag(_grab(screen, mid, y, s, 40, 80, 420, 820))
            if info and info[0] >= FULL and info[1]:
                user32.SetCursorPos(round(mid + (40 + info[1][0]) * s), round(y + (80 + info[1][1]) * s))
                time.sleep(0.2)
                for flags in (0x0002, 0x0004):
                    event = hh.INPUT(0, hh.INPUTUNION(mi=hh.MOUSEINPUT(0, 0, 0, flags, 0, 0)))
                    user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(hh.INPUT))
                    time.sleep(0.05)
                self.next_bag, self.next_cast = now + 15, now + 3
                return "log", "กระเป๋าเต็ม: กดขายปลาทั้งหมด"
        if button and now - self.last_bar > 2.5 and now >= self.next_cast:
            hh.press(user32, 0x39)
            self.next_cast = now + 3
        return None
