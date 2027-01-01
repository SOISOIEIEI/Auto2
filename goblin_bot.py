"""ตีก็อบลิน: ตีเฉพาะตอนมีหลอดเลือด ล็อคตัวใหม่ เลือกใช้สกิล 1-3 ได้ (SOISOI)"""
import ctypes
import time

import cv2
import numpy as np

import herb_helper as hh

CAST_EVERY = 0.8
SKILLS = False                 # เปิด = สลับคลิกซ้ายกับปุ่ม 1 2 3
LOCK = 0x3A                    # Caps Lock


def click(user32):
    for flags in (0x0002, 0x0004):
        event = hh.INPUT(0, hh.INPUTUNION(mi=hh.MOUSEINPUT(0, 0, 0, flags, 0, 0)))
        user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(hh.INPUT))
        time.sleep(0.04)


def goblin_alive(img):
    b, g, r = (img[..., i].astype(np.int16) for i in range(3))
    columns = ((r > 110) & (r - g > 60) & (r - b > 60)).mean(axis=0) > 0.7
    return bool(columns[:14].any() and columns.sum() >= 8)


class GoblinBot:
    def __init__(self):
        self.reset()

    def reset(self):
        self.gone_since = self.next_cast = 0.0
        self.turn = 0

    def step(self, screen, user32, x, y, w, h):
        now, s = time.monotonic(), h / 1080
        shot = np.asarray(screen.grab({"left": round(x + w / 2 - 146 * s), "top": round(y + 58 * s),
                                       "width": round(322 * s), "height": round(6 * s)}))
        if s != 1:
            shot = cv2.resize(shot, (322, 6))
        if not goblin_alive(shot):
            self.gone_since = self.gone_since or now
            return None
        new_target = self.gone_since and now - self.gone_since > 3.0
        self.gone_since = 0.0
        if new_target:
            hh.press(user32, LOCK)
            self.next_cast = now + 0.3
            return "log", "ล็อคก็อบลินตัวใหม่"
        if now < self.next_cast:
            return None
        casts = (None, 0x02, None, 0x03, None, 0x04) if SKILLS else (None,)
        key = casts[self.turn % len(casts)]
        if key is None:
            click(user32)
        else:
            hh.press(user32, key)
        self.turn += 1
        self.next_cast = now + CAST_EVERY
        return "goblin", ""
