"""ตีก็อบลิน: หมุนหาจากจุดแดงในแผนที่ (360 องศา) ร่ายคาถา และกด Q สวนเมื่อมีวงเตือน (พัฒนาโดย SOISOI)"""
import ctypes
import math
import time

import cv2
import numpy as np

import herb_helper as hh

CAST_EVERY = 0.8
CASTS = (None, 0x02, None, 0x03, None, 0x04)    # None = คลิกซ้าย, อื่น ๆ = ปุ่ม 1 2 3
LOCK = 0x3A                                     # Caps Lock = ล็อคเป้า
GUARD = 0x10                                    # Q = สวนกลับ
FORWARD = 0x11                                  # W

GUARD_GAP = 1.0     # กด Q แล้วเว้นกี่วินาทีก่อนกดซ้ำ
TURN_GAIN = 4       # ระยะเมาส์ต่อ 1 องศา: หมุนเลยเป้าให้ลด หมุนช้าให้เพิ่ม
TURN_MAX = 300      # หมุนได้ไกลสุดต่อครั้ง
SPIN = 160          # ระยะหมุนต่อครั้งตอนแผนที่ไม่มีจุดแดง
AIM = 15            # จุดแดงอยู่ในมุมนี้ (องศา) ถือว่าหันตรงแล้ว
WALK_AT = 75        # จุดแดงไกลกว่านี้ (พิกเซลบนแผนที่) ให้เดินเข้าหา
WALK_TIME = 0.15    # เดินครั้งละกี่วินาที (0 = ไม่เดิน)

MAP_X, MAP_Y, MAP_R = 161, 933, 108             # กลางแผนที่ (จอ 1920x1080)


def goblin_alive(img):
    """img = แถบกลางบนจอ มีหลอดเลือดสีแดงของก็อบลินไหม"""
    b, g, r = (img[..., i].astype(np.int16) for i in range(3))
    columns = ((r > 110) & (r - g > 60) & (r - b > 60)).mean(axis=0) > 0.7
    return bool(columns[:14].any() and columns.sum() >= 8)


def find_dots(img):
    """img = ภาพแผนที่ (กว้างสูง MAP_R*2) คืน [(มุมองศา, ระยะ)] ของจุดแดง เรียงจากใกล้สุด
    มุม 0 = ข้างหน้า, บวก = ทางขวา"""
    hsv = cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    red = (((h <= 7) | (h >= 173)) & (s > 190) & (v > 150)).astype(np.uint8)
    count, _, stats, centers = cv2.connectedComponentsWithStats(red)
    dots = []
    for i in range(1, count):
        dx, dy = centers[i][0] - MAP_R, centers[i][1] - MAP_R
        distance = math.hypot(dx, dy)
        if 5 <= stats[i, cv2.CC_STAT_AREA] <= 250 and distance < MAP_R - 6:
            dots.append((math.degrees(math.atan2(dx, -dy)), distance))
    return sorted(dots, key=lambda d: d[1])


def find_warning(img):
    """img = ภาพรอบตัวละคร (สเกล 1080p) มีวงเตือนสีเหลือง/แดงรอบหัวไหม"""
    hsv = cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2HSV)
    for low, high in (((15, 140, 170), (34, 255, 255)), ((0, 190, 190), (7, 255, 255))):
        mask = cv2.inRange(hsv, low, high)
        if cv2.countNonZero(mask) < 250:
            continue
        circles = cv2.HoughCircles(cv2.GaussianBlur(mask, (5, 5), 1), cv2.HOUGH_GRADIENT, 1.2, 100,
                                   param1=100, param2=16, minRadius=40, maxRadius=85)
        if circles is None:
            continue
        ys, xs = np.nonzero(mask)
        for cx, cy, r in circles[0][:4]:
            d = np.hypot(xs - cx, ys - cy)
            ring = np.abs(d - r) <= 6
            angles = ((np.arctan2(ys[ring] - cy, xs[ring] - cx) + math.pi) * 36 / (2 * math.pi)).astype(int)
            covered = len(np.unique(angles % 36)) / 36
            inside = (d < r * 0.55).sum() / (math.pi * (r * 0.55) ** 2)       # วงต้องกลวง
            outside = ((d > r * 1.3) & (d < r * 1.6)).sum() / (math.pi * r * r * 0.87)
            if covered >= 0.6 and inside < 0.08 and outside < 0.10:
                return True
    return False


def _mouse(user32, flags, dx=0):
    event = hh.INPUT(0, hh.INPUTUNION(mi=hh.MOUSEINPUT(dx, 0, 0, flags, 0, 0)))
    user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(hh.INPUT))


def click(user32):
    for flags in (0x0002, 0x0004):              # ปุ่มซ้ายลง แล้วขึ้น
        _mouse(user32, flags)
        time.sleep(0.04)


def turn(user32, amount):
    for _ in range(5):
        _mouse(user32, 0x0001, int(amount / 5))
        time.sleep(0.01)


def walk(user32, seconds):
    for flags in (0x0008, 0x000A):
        event = hh.INPUT(1, hh.INPUTUNION(ki=hh.KEYBDINPUT(0, FORWARD, flags, 0, 0)))
        user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(hh.INPUT))
        if flags == 0x0008:
            time.sleep(seconds)


class GoblinBot:
    def __init__(self):
        self.reset()

    def reset(self):
        self.seen = self.next_turn = self.next_cast = self.guarded = 0.0
        self.ahead = -10.0                      # เวลาล่าสุดที่เห็นจุดแดงอยู่ข้างหน้า
        self.had_target = False
        self.turn = 0

    def step(self, screen, user32, x, y, w, h):
        """ทำงานหนึ่งรอบ คืน (ชนิด, ข้อความ) หรือ None"""
        now, s = time.monotonic(), h / 1080
        ctypes.windll.kernel32.SetThreadExecutionState(3)   # กันจอดับตอน AFK
        mid = x + w / 2

        def grab(left, top, width, height):
            shot = np.asarray(screen.grab({"left": round(left), "top": round(y + top * s),
                                           "width": round(width * s), "height": round(height * s)}))
            return shot if s == 1 else cv2.resize(shot, (width, height))

        # 1) สวนกลับมาก่อนอย่างอื่น
        if now - self.guarded >= GUARD_GAP and find_warning(grab(mid - 400 * s, 200, 800, 550)):
            hh.press(user32, GUARD)
            self.guarded = now
            self.next_cast = max(self.next_cast, now + 0.4)
            return "goblin", "เจอวงเตือน กด Q"

        target = goblin_alive(grab(mid - 146 * s, 58, 322, 6))
        dots = find_dots(grab(x + (MAP_X - MAP_R) * s, MAP_Y - MAP_R, MAP_R * 2, MAP_R * 2))
        if dots and abs(dots[0][0]) <= 30:
            self.ahead = now
        # จุดแดงที่อยู่ตรงหน้าอาจถูกลูกศรตัวเราบังจนมองไม่เห็น ให้ถือว่ายังอยู่สักครู่
        hidden = not dots and now - self.ahead < 2.5
        if target:
            new = not self.had_target and now - self.seen > 3.0
            self.seen, self.had_target = now, True
            if new:
                hh.press(user32, LOCK)
                return "log", "ล็อคก็อบลินตัวใหม่"
        elif now - self.seen > 1.0:
            self.had_target = False

        # 2) ยังไม่มีเป้า: หันตามจุดแดง หรือหมุนรอบตัวจนเจอ
        if not self.had_target and not hidden:
            if now < self.next_turn:
                return None
            if not dots:
                turn(user32, SPIN)
                self.next_turn = now + 0.12
                return None
            angle, distance = dots[0]
            if abs(angle) > AIM:
                turn(user32, max(-TURN_MAX, min(TURN_MAX, angle * TURN_GAIN)))
                self.next_turn = now + 0.2          # รอแผนที่หมุนตามก่อนอ่านใหม่
                return None
            if distance > WALK_AT and WALK_TIME:
                walk(user32, WALK_TIME)

        # 3) ร่ายคาถา
        if now >= self.next_cast and (target or dots or hidden):
            key = CASTS[self.turn % len(CASTS)]
            if key is None:
                click(user32)
            else:
                hh.press(user32, key)
            self.turn += 1
            self.next_cast = now + CAST_EVERY
            return "goblin", ""
        return None
