"""บอทตกปลา: กด F เมื่อเข็มสีขาวอยู่ในแถบเขียว
F8 = พัก/ทำต่อ    F9 = บันทึกภาพที่บอทมองเห็น (debug.png)    F10 = ปิด
"""
import ctypes
import ctypes.wintypes as wt
import time
from pathlib import Path

import numpy as np

GAME_TITLE = "Hogwarts Legacy"   # บางส่วนของชื่อหน้าต่างเกม
MARGIN = 0.20                    # เว้นขอบแถบเขียวข้างละ 20% กันกดพลาด


def bar_region(left, top, width, height):
    """ตำแหน่งแถบมินิเกม (กลางจอด้านล่าง) วัดจากคลิป 1920x1080"""
    s = height / 1080
    region = {"left": round(left + width / 2 - 172 * s), "top": round(top + height - 142 * s),
              "width": round(344 * s), "height": max(4, round(14 * s))}
    return region, s


def detect(img, s):
    """รับภาพ BGR(A) ของแถบ คืน (ขอบเขียวซ้าย, ขอบเขียวขวา, ตำแหน่งเข็ม) หรือ None"""
    b, g, r = (img[..., i].astype(np.int16) for i in range(3))
    green = (g - r > 40) & (g - b > 10) & (g > 90) & (g < 200)
    white = np.minimum(np.minimum(r, g), b) > 190
    dark = np.maximum(np.maximum(r, g), b) < 90
    if (green | white | dark).mean() < 0.85:        # ไม่ใช่แถบมินิเกม
        return None
    gx = np.flatnonzero(green.mean(axis=0) > 0.6)
    wx = np.flatnonzero(white.mean(axis=0) > 0.7)
    if gx.size == 0 or wx.size == 0:
        return None
    green_w = gx[-1] - gx[0] + 1
    if not 30 * s <= green_w <= 260 * s or gx.size < 0.75 * green_w:
        return None
    if wx[-1] - wx[0] + 1 > 12 * s:                 # เข็มต้องเป็นเส้นบาง
        return None
    return int(gx[0]), int(gx[-1]), float(wx.mean())


class Fisher:
    """ตัดสินใจว่าจะกดเมื่อไร (กดครั้งเดียวต่อปลาหนึ่งตัว)"""

    def __init__(self):
        self.reset()

    def reset(self):
        self.seen, self.left, self.right = 0, None, None
        self.pressed, self.last_seen = False, 0.0

    def update(self, found, now):
        if found is None:
            if now - self.last_seen > 0.4:          # แถบหายไปแล้ว พร้อมรอบใหม่
                self.reset()
            return False
        left, right, needle = found
        self.last_seen = now
        self.seen += 1
        self.left = left if self.left is None else min(self.left, left)
        self.right = right if self.right is None else max(self.right, right)
        if self.pressed or self.seen < 2:
            return False
        pad = (self.right - self.left) * MARGIN
        if self.left + pad <= needle <= self.right - pad:
            self.pressed = True
            return True
        return False


# ---------- ส่วนที่ใช้บน Windows ----------
ULONG_PTR = ctypes.c_size_t


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wt.WORD), ("wScan", wt.WORD), ("dwFlags", wt.DWORD),
                ("time", wt.DWORD), ("dwExtraInfo", ULONG_PTR)]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", wt.LONG), ("dy", wt.LONG), ("mouseData", wt.DWORD),
                ("dwFlags", wt.DWORD), ("time", wt.DWORD), ("dwExtraInfo", ULONG_PTR)]


class INPUTUNION(ctypes.Union):
    _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wt.DWORD), ("u", INPUTUNION)]


def press_f(user32):
    for flags in (0x0008, 0x0008 | 0x0002):         # กดลง แล้วปล่อย (scan code)
        event = INPUT(1, INPUTUNION(ki=KEYBDINPUT(0, 0x21, flags, 0, 0)))
        user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(INPUT))
        time.sleep(0.05)


def foreground_window(user32):
    hwnd = user32.GetForegroundWindow()
    title = ctypes.create_unicode_buffer(256)
    user32.GetWindowTextW(hwnd, title, 256)
    rect, origin = wt.RECT(), wt.POINT(0, 0)
    user32.GetClientRect(hwnd, ctypes.byref(rect))
    user32.ClientToScreen(hwnd, ctypes.byref(origin))
    return title.value, (origin.x, origin.y, rect.right, rect.bottom)


def main():
    import mss
    import mss.tools

    user32 = ctypes.windll.user32
    user32.GetForegroundWindow.restype = wt.HWND
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)   # ให้พิกัดตรงแม้ Windows ขยายจอ
    except (AttributeError, OSError):
        user32.SetProcessDPIAware()

    held = {}

    def tapped(vk):
        down = bool(user32.GetAsyncKeyState(vk) & 0x8000)
        was, held[vk] = held.get(vk, False), down
        return down and not was

    fisher, paused, count, status = Fisher(), False, 0, None
    print(__doc__)

    with mss.mss() as screen:
        while True:
            if tapped(0x79):                              # F10
                break
            if tapped(0x77):                              # F8
                paused = not paused
                fisher.reset()

            title, (x, y, w, h) = foreground_window(user32)
            in_game = GAME_TITLE.lower() in title.lower() and h > 0
            new_status = ("พักอยู่ (กด F8 เพื่อทำต่อ)" if paused else
                          "กำลังเฝ้าแถบตกปลา..." if in_game else
                          f"รอหน้าต่างเกม (หน้าต่างตอนนี้: {title!r})")
            if new_status != status:
                status = new_status
                print(status)

            if tapped(0x78) and in_game:                  # F9
                s = h / 1080
                area = {"left": round(x + w / 2 - 260 * s), "top": round(y + h - 250 * s),
                        "width": round(520 * s), "height": round(220 * s)}
                shot = screen.grab(area)
                path = Path(__file__).with_name("debug.png")
                mss.tools.to_png(shot.rgb, shot.size, output=str(path))
                print("บันทึกภาพแล้ว:", path)

            if paused or not in_game:
                time.sleep(0.05)
                continue

            region, s = bar_region(x, y, w, h)
            found = detect(np.asarray(screen.grab(region)), s)
            if fisher.update(found, time.monotonic()):
                press_f(user32)
                count += 1
                print(f"กด F แล้ว (ครั้งที่ {count})")
            time.sleep(0.005)


if __name__ == "__main__":
    main()
