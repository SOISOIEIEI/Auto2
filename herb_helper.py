"""ตัวช่วยเก็บสมุนไพร: คุณวิ่งหาต้นเอง โปรแกรมกด F และ Space ให้
F8 = พัก/ทำต่อ    F10 = ปิด
"""
import base64
import ctypes
import ctypes.wintypes as wt
import time

import cv2
import numpy as np

GAME_TITLE = "Hogwarts Legacy"
LEAD = 0.04      # กด Space ล่วงหน้ากี่วินาที: กดช้าไปให้เพิ่ม, เร็วไปให้ลด
MATCH = 0.65     # ความเหมือนขั้นต่ำของปุ่ม F COLLECT
TEMPLATE = cv2.imdecode(np.frombuffer(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAH4AAAAgCAAAAADxzJPTAAABL0lEQVRIDcXBQXLjSAAEMeT/H10rNaUNXsa+mUAelUflUXlUHpVH5VF5VO7mkj+Su7nkj+Ru8qt5y9uQY3JMjnnLMW/N/0LuJr+YvCyMmLxMjskx+RhhLSws5G7ys8nX5G3C5Jgck8vkZvnI3eRny9fksjA5JsfkstwtH7mbS/5h8jW5TEyOyTE5JnfLR+7mkn+YfE0uE5NjcsxbTO6Wj9xNfjT5mlwmJsfkmFhM7paP3E1+NPmaXCYmx+RYLpO75SN3kx9NviaXickxOSbH5G75yN3kZ5Ov5bIwOSbH5DK5WT5yN/nZ5GvyNmFyTI7JZeRteVk+cjf5xZARIyMvE5YJy8SEISMvy0fuJr+alxxDjjkyR+bI27zkbeSSu8mfyqPyqDwqj8qj8qg8Ko/6D59mgSEsKInRAAAAAElFTkSuQmCC"), np.uint8), 0)


# ขนาดปุ่มที่ลองหา (จอ 16:10, 4:3 หรือสเกล UI ต่างกัน ปุ่มจะไม่เท่าเดิม)
SCALES = (1.0, 0.95, 1.05, 0.9, 1.1, 0.85, 1.15, 0.8, 1.2, 0.75, 1.25, 0.7, 1.33, 1.4)
_search = {"hit": (1.0, 170), "turn": 0}


def white_mask(img):
    return (img[..., :3].min(axis=2) > 170).astype(np.uint8) * 255


def find_collect(img):
    """img = ภาพกลางจอ (สเกล 1080p) มีปุ่ม F COLLECT ไหม
    ลองครั้งละไม่กี่ขนาดแล้วหมุนเวียนไป จะได้ไม่ถ่วงบอทตัวอื่น"""
    turn = _search["turn"]
    _search["turn"] = (turn + 1) % len(SCALES)
    level = (170, 210)[turn // (len(SCALES) // 2)]          # 210 สำหรับจอสว่าง
    tries = dict.fromkeys((_search["hit"],
                           (SCALES[turn * 2 % len(SCALES)], level),
                           (SCALES[(turn * 2 + 1) % len(SCALES)], level)))
    low = cv2.min(cv2.min(img[..., 0], img[..., 1]), img[..., 2])     # คำนวณครั้งเดียว ใช้ทุกขนาด
    for scale, floor in tries:
        template = TEMPLATE if scale == 1 else cv2.resize(TEMPLATE, None, fx=scale, fy=scale)
        mask = cv2.threshold(low, floor, 255, cv2.THRESH_BINARY)[1]
        small = [cv2.resize(a, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA) for a in (mask, template)]
        _, rough, _, (x, y) = cv2.minMaxLoc(cv2.matchTemplate(*small, cv2.TM_CCOEFF_NORMED))
        if rough < 0.45:                                    # ค้นหยาบที่ครึ่งขนาดก่อน จะได้เร็ว
            continue
        th, tw = template.shape
        near = mask[max(0, 2 * y - 4):2 * y + th + 4, max(0, 2 * x - 4):2 * x + tw + 4]
        if cv2.matchTemplate(near, template, cv2.TM_CCOEFF_NORMED).max() >= MATCH:
            _search["hit"] = (scale, floor)
            return True
    return False


def find_bar(img, s):
    """คืน (กลางแถบทอง, ความกว้างแถบทอง, ตำแหน่งเข็มหรือ None) ถ้าไม่เจอคืน None"""
    b, g, r = (img[..., i].astype(np.int16) for i in range(3))
    white = np.minimum(np.minimum(r, g), b) > 190
    gold = (r > 130) & (g > 130) & (g - b > 30) & ~white
    green = (g - r > 30) & (g > 70) & ~gold & ~white
    dark = np.maximum(np.maximum(r, g), b) < 80
    if dark.mean() < 0.55 or (dark | white | gold | green).mean() < 0.85:
        return None
    gx, yx, wx = (np.flatnonzero(m.mean(axis=0) > 0.6) for m in (green, gold, white))
    if gx.size == 0 or yx.size == 0:
        return None
    width = yx[-1] - yx[0] + 1
    if not 25 * s <= width <= 60 * s or not (gx[0] < yx[0] and gx[-1] > yx[-1]):
        return None
    needle = float(wx.mean()) if wx.size and wx[-1] - wx[0] < 12 * s else None
    return float(yx[0] + yx[-1]) / 2, float(width), needle


class Cutter:
    """ทำนายตำแหน่งเข็ม แล้วบอกว่าควรกด Space ตอนไหน"""

    def __init__(self):
        self.reset()

    def reset(self):
        self.track, self.ahead, self.pressed = [], None, None

    def update(self, bar, now):
        center, width, x = bar
        if x is None:
            return False
        if self.pressed:
            when, where = self.pressed
            if now - when > 1.0 and abs(x - where) > width:   # เกมไม่รับปุ่ม ลองใหม่
                self.reset()
            return False
        if self.track and x == self.track[-1][1]:             # เกมยังไม่วาดเฟรมใหม่
            return False
        if len(self.track) > 1 and (x - self.track[-1][1]) * (self.track[-1][1] - self.track[-2][1]) < 0:
            self.track, self.ahead = self.track[-1:], None    # เข็มเด้งกลับ
        self.track = [p for p in self.track if now - p[0] <= 0.1] + [(now, x)]
        if len(self.track) < 3:
            return False
        t0, x0 = self.track[0]
        ahead = x + (x - x0) / (now - t0) * LEAD
        crossed = self.ahead is not None and (self.ahead - center) * (ahead - center) <= 0
        self.ahead = ahead
        if crossed or abs(ahead - center) <= width * 0.25:
            self.pressed = (now, x)
            return True
        return False


# ---------- ส่วนที่ใช้บน Windows ----------
class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wt.WORD), ("wScan", wt.WORD), ("dwFlags", wt.DWORD),
                ("time", wt.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", wt.LONG), ("dy", wt.LONG), ("mouseData", wt.DWORD),
                ("dwFlags", wt.DWORD), ("time", wt.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class INPUTUNION(ctypes.Union):
    _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wt.DWORD), ("u", INPUTUNION)]


def press(user32, scan):
    for flags in (0x0008, 0x000A):                   # กดลง แล้วปล่อย
        event = INPUT(1, INPUTUNION(ki=KEYBDINPUT(0, scan, flags, 0, 0)))
        user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(INPUT))
        time.sleep(0.03)


def main():
    import mss

    user32 = ctypes.windll.user32
    user32.GetForegroundWindow.restype = wt.HWND
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except (AttributeError, OSError):
        user32.SetProcessDPIAware()

    held = {}

    def tapped(vk):
        down = bool(user32.GetAsyncKeyState(vk) & 0x8000)
        was, held[vk] = held.get(vk, False), down
        return down and not was

    cutter, paused, last_bar, last_f = Cutter(), False, 0.0, 0.0
    print(__doc__)

    with mss.mss() as screen:
        while not tapped(0x79):                                  # F10
            if tapped(0x77):                                     # F8
                paused = not paused
                cutter.reset()
                print("พัก" if paused else "ทำต่อ")

            hwnd = user32.GetForegroundWindow()
            title = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(hwnd, title, 256)
            rect, origin = wt.RECT(), wt.POINT(0, 0)
            user32.GetClientRect(hwnd, ctypes.byref(rect))
            user32.ClientToScreen(hwnd, ctypes.byref(origin))
            w, h = rect.right, rect.bottom
            if paused or h <= 0 or GAME_TITLE.lower() not in title.value.lower():
                time.sleep(0.05)
                continue

            s = h / 1080
            mid = origin.x + w / 2

            def grab(dx, y, width, height):
                return np.asarray(screen.grab({
                    "left": round(mid + dx * s), "top": round(origin.y + y * s),
                    "width": round(width * s), "height": round(height * s)}))

            bar = find_bar(grab(-218, 560, 436, 20), s)
            now = time.perf_counter()
            if bar:
                last_bar = now
                if cutter.update(bar, now):
                    press(user32, 0x39)                          # Space
                    print("กด Space")
            elif now - last_bar > 0.4:
                cutter.reset()
                if now - last_f > 1.5:
                    area = grab(-480, 270, 960, 630)
                    if s != 1:
                        area = cv2.resize(area, (960, 630))
                    if find_collect(area):
                        press(user32, 0x21)                      # F
                        last_f = now
                        print("กด F")
            time.sleep(0.001)


if __name__ == "__main__":
    main()
