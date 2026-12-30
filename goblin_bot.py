"""ตีก็อบลิน: ตั้งท่า "ยืนชิล" ผ่านเมนู F4 แล้วร่ายคาถาเมื่อมีก็อบลิน (พัฒนาโดย SOISOI)"""
import base64
import ctypes
import time

import cv2
import numpy as np

import herb_helper as hh

CAST_EVERY = 0.8
CASTS = (None, 0x02, None, 0x03, None, 0x04)    # None = คลิกซ้าย, อื่น ๆ = ปุ่ม 1 2 3
F4 = 0x3E
LOCK = 0x3A                                     # Caps Lock = ล็อคเป้า
LOOK = 250                                      # ระยะส่ายกล้องหาเป้า (หน่วยเมาส์)
SWEEP = (1, -1, -1, 1)                          # ขวา กลาง ซ้าย กลาง


def _load(text):
    return cv2.imdecode(np.frombuffer(base64.b64decode(text), np.uint8), 0)


BUTTON = _load("iVBORw0KGgoAAAANSUhEUgAAAEAAAAAZCAAAAACkg3c9AAAAeElEQVQ4EaXBwW3YABAEMU7/RW8kwG8r8JE5ylGOcpSjHOU15E/CvPJjXvk/OQqjyWIaTeaRDzExWUwMeS0fwmSymEyTx8jvwmiymCyTeeRDmEwT02SaWD6EyWQyWaaJye/CPGJemUdGy4cc5ShHOcpRjnKUoxz9A9JHMxpsrTjHAAAAAElFTkSuQmCC")
PILL = _load("iVBORw0KGgoAAAANSUhEUgAAAIYAAAAaCAAAAABXtnt1AAABSklEQVRIDc3BUW7cSAAFMdb9D/3SMuQNdjzJhxAYJvPePJGH8s7yvfLG8s3yby1/s7yVYy2/LY8tf7O8lbnkt+Wx5TZH/m95K18ttxGWPxvyaXkijBj5sNyGWP5oMrktn0aOkcuIkVeZ3CbHchtisZjMpZHLZHJbjuXDYrGYTJi8yPKf5Vhu02SxmIxGI8dkcluO5cMyMVlYjuVFTG7LsdymyWIxmVhMjsnkthzLMWIyWViO5UWOycRyLLfJtFhMJhaTYzK5LcdislhMFpZjeZHLtLAcy21ixGIysZgck8ltOZaFZWKysBzLi1wmi+VYbhMjppGJxeQyR27LsSwsE5OF5VheZI4YclluEybmkonF5DLk03JMRsvEZGE5lhf5anlseSJfLY8tT+Sr5bHlifxbyxN5Y/lmeWf5XnlvnshD+RHyI+RHyI/wC4lgvBvKsYUMAAAAAElFTkSuQmCC")


def mask(img):
    return (cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2GRAY) > 150).astype(np.uint8) * 255


def match(img, template):
    result = cv2.matchTemplate(mask(img), template, cv2.TM_CCOEFF_NORMED)
    _, score, _, place = cv2.minMaxLoc(result)
    return score, place


def goblin_alive(img):
    """img = แถบกลางบนจอ มีหลอดเลือดสีแดงของก็อบลินไหม"""
    b, g, r = (img[..., i].astype(np.int16) for i in range(3))
    columns = ((r > 110) & (r - g > 60) & (r - b > 60)).mean(axis=0) > 0.7
    return bool(columns[:14].any() and columns.sum() >= 8)


class GoblinBot:
    def __init__(self):
        self.reset()

    def reset(self):
        self.pose = self.missing = None
        self.seen = self.next_look = 0.0
        self.looks = 0
        self.wait = self.next_cast = 0.0
        self.fails = self.turn = 0

    def step(self, screen, user32, x, y, w, h):
        """ทำงานหนึ่งรอบ คืน (ชนิด, ข้อความ) หรือ None"""
        now, s = time.monotonic(), h / 1080
        ctypes.windll.kernel32.SetThreadExecutionState(3)   # กันจอดับตอน AFK

        def grab(left, top, width, height):
            shot = np.asarray(screen.grab({"left": round(left), "top": round(y + top * s),
                                           "width": round(width * s), "height": round(height * s)}))
            return shot if s == 1 else cv2.resize(shot, (width, height))

        def click(position=None):
            if position:
                user32.SetCursorPos(*position)
                time.sleep(0.15)
            for flags in (0x0002, 0x0004):       # ปุ่มซ้ายลง แล้วขึ้น
                event = hh.INPUT(0, hh.INPUTUNION(mi=hh.MOUSEINPUT(0, 0, 0, flags, 0, 0)))
                user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(hh.INPUT))
                time.sleep(0.04)

        def button():
            left = x + w - 480 * s
            score, (px, py) = match(grab(left, 100, 480, 900), BUTTON)
            if score < 0.75:
                return None
            return (round(left + (px + BUTTON.shape[1] / 2) * s),
                    round(y + (100 + py + BUTTON.shape[0] / 2) * s))

        def set_pose():
            position = button()                  # เมนูอาจเปิดค้างอยู่แล้ว
            if position is None:
                hh.press(user32, F4)
                yield 1.0
                position = button()
            if position is None:
                self.fails += 1
                hh.press(user32, F4)
                yield 1.5
                return
            click(position)
            yield 0.6
            hh.press(user32, F4)
            yield 1.5

        if self.pose:                            # กำลังตั้งท่าอยู่ ทำทีละขั้น
            if now >= self.wait:
                delay = next(self.pose, None)
                if delay is None:
                    self.pose = self.missing = None
                else:
                    self.wait = now + delay
            return None

        mid = x + w / 2
        if match(grab(mid - 60 * s, 850, 320, 60), PILL)[0] < 0.7:
            self.missing = self.missing or now
            if now - self.missing < 2.0:
                return None
            if self.fails >= 3:
                self.fails, self.missing = 0, now + 28          # พักแล้วลองใหม่
                return "log", "ตั้งท่าไม่สำเร็จ จะลองใหม่ใน 30 วินาที"
            self.pose, self.wait = set_pose(), now
            return "log", "กำลังตั้งท่ายืนชิล"
        self.missing, self.fails = None, 0

        if not goblin_alive(grab(mid - 146 * s, 58, 322, 6)):
            self.seen = self.seen or now
            if now - self.seen > 4.0 and now >= self.next_look:    # ส่ายกล้องหาตัวใหม่
                move = SWEEP[self.looks % len(SWEEP)] * LOOK
                for _ in range(10):
                    event = hh.INPUT(0, hh.INPUTUNION(mi=hh.MOUSEINPUT(move // 10, 0, 0, 0x0001, 0, 0)))
                    user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(hh.INPUT))
                    time.sleep(0.02)
                self.looks += 1
                self.next_look = now + 1.5
            return None
        new_target = self.seen and now - self.seen > 3.0      # หายไปนาน = ตัวใหม่
        self.seen = 0.0
        if new_target:
            hh.press(user32, LOCK)
            return "log", "ล็อคก็อบลินตัวใหม่"
        if now >= self.next_cast:
            key = CASTS[self.turn % len(CASTS)]
            if key is None:
                click()
            else:
                hh.press(user32, key)
            self.turn += 1
            self.next_cast = now + CAST_EVERY
            return "goblin", ""
        return None
