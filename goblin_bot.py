"""ตีก็อบลิน: หมุนหาเฉพาะตอนก็อบลินเกิด ล็อคเป้าแล้วคลิกซ้ายอย่างเดียว
กด Q เมื่อมีวงเหลืองบนหัว และกด F4 สั่งยืนชิล (พัฒนาโดย SOISOI)"""
import base64
import ctypes
import math
import time

import cv2
import numpy as np

import herb_helper as hh

CAST_EVERY = 0.8    # คลิกซ้ายทุกกี่วินาที
LOCK = 0x3A         # Caps Lock = ล็อคเป้า
GUARD = 0x10        # Q = สวนกลับ
EMOTE = 0x3E        # F4 = เมนูท่าทาง

GUARD_GAP = 1.0     # กด Q แล้วเว้นกี่วินาทีก่อนกดซ้ำ
SPIN = 160          # ระยะหมุนเมาส์ต่อครั้ง: หมุนเลยเป้าให้ลด หมุนช้าให้เพิ่ม
LOCK_WAIT = 0.4     # กดล็อคแล้วรอดูหลอดเลือดกี่วินาที
STAND = True        # False = ไม่ต้องกด F4 ยืนชิล
SKILLS = False      # เปิด = สลับคลิกซ้ายกับปุ่ม 1 2 3
NEW_GAP = 3.0       # หลอดเลือดหายเกินกี่วินาที นับเป็นก็อบลินตัวใหม่


def _template(data):
    return cv2.imdecode(np.frombuffer(base64.b64decode(data), np.uint8), 0)


BANNER = _template("iVBORw0KGgoAAAANSUhEUgAAADYAAAAWCAAAAACugjA3AAADwElEQVQ4EV3B208cVRwH8O/vnDMz7A7L7AWQ+60gEKBoC9Ga2kYbsEZjojE+NL6aJv5NvuibPtjEpq1Uo5I2KeiDgKUkpaVAYIFddstld2fncs7PxsRE+/nQJDPYaAYz/o8YYAYYRhCDmQjEYIBBY2QMCCDGy5gBwyDWQhBIwDATEQyDJnX9RCSVAJjxXwQGCBwZaCNtstKmUtMq4ZBvbBrRYZVsqQReRgQCgclEx86byVKxWq8ZaVtCG0V9gDEMpZiI8S9iAEIAEEqwzrvXs3/9dkiGpCWIIk39SgFgNixEzPgHKeIYgvECEUt3z72eXZ4r2radzDZEJ6c+DVjJFAdhLZCOqBnSlhXGslGGNcupGzaQdmySOjXVsLdxbDju+Ci5vbVTpn47128KxQY3YJIgq+q7NnxSMowSgokj33FJ2glZL/tRFAx80fZkYbVEXcneaf146b3Zh0/0ZEL2zv0+M1b53h+e/nP13VY48db82KXqZrnD279VymS9dPMF9+uVOrWnht8J1zY/vXJ3qT5YVzPrSwMj9W9q59+/P/92irPNxzc7L8j1fG9297vDXMZLipmur5aIWr2JD/21k5mzd55pb73+WfYg32bdNK9fXrw37gTW2cxcvatzJ9+d2b9dSlqOm57t/nYlQbnM9LXgj423ppZNW+fCo4teaauj8RdnYvDB2tX+owfjQz8WMoN7uz3pg7miReS2fzBw45FHTc2Xvzy9fzg9smh3pxYeX9QHNOzN58bsn1ZnW46eTnTfrrW3b+6cyRV+KMi6TvV9PHhj1aOW7Bufh+sNw4lfg9amZ4Wxw4Pe8ablVK+6uzjuKadP/Kz7e4r7rcndW4fKj5vOXO25s+nRtEr19HR30s7KRuOsvVsq1pu6moMCzq3cs8+fE0F+5WnmWsdxMb++fOzYJvnqcOKh1UpTzLK5PRMWC3vOJXd/qxS7ubTar40W1+OhIa4UD7az10eq2xsbO76yQA1Za8dtoxFmGGMEmdhqw/HzCiddh4OowURQMjYm9ls+6YvK+d1CIAxFZWVV4NEogwEIKYSQOghDkdY+ErJiu/ArgXIUZ17rtMPy7rYvARP4uikKaExIwUaziUGahYRMnxwi551qAjiUIo6tzCtpOippBoijg9pAUKZRy1LQkQ5rmiEsR8jGkxJy6fi0ikZXm6gaaPYy8iRosQzIRHu1vvg59dhKCGJmwwQQSErWZEmjGYKgjWCGkDBwBAATxKxgaIgBEMAgAgMgEiSYAQIDzJIAw6AXGMSxoJjob6+56mRCc2XRAAAAAElFTkSuQmCC")      # คำว่า "มอนอยู่"
HINT = _template("iVBORw0KGgoAAAANSUhEUgAAAFUAAAAVCAAAAAASxv3qAAAFLUlEQVQ4EW3By2+cZxUH4N8573eZ+4zHY4/tSePYaeLY9BaUUgXCAgNtSkWbtrEEKyQ2LPgbWLBnxb/Alk0lJBaoCNRFVaijpDgXJ546HsdJx5n7eGa+23tO7ZRKqPR5aGFtreoJnyAmKAjfQACBQAAUgCigEMV/Ef4XJ8PNmwn9YDm3H7AVFREFFIoTBMXXCCACCCdUFVBVIXybJHN2IdykX4XNVmwAFasEVSiILAgKIhIFmJVZBCAmEhGwihJUQdBjhK8QALJ+daVySL/d3nXBDimMSZiFkMC4SeJFSQpWjVFRFvUkhutAxKoqyBgkqqQioniGCARiUluordCbHRKRRGFL/mO/MHGdceCf6bdnu4P5cGCKubgzLnWOlnEk+fQwUA9h3y3kKBYrAo1F8QwDxMyAOSq9TVeGOREbx7kLp52HufTdVqyJN99pT3c6lcmkWF1c/fyWGcfFYKj5vE3ESNDTTNaR2IpKEgueIQZ5jmGw0879kq70U1CRydy1C2gUzL8+Oaj4xh0PaTDJB7Yy+9J7Wx8MjTsZheSlfJZYJRlHJuNFzNEocAhfISXPgMi43cJ1Wn/KhlSCmTdXTSNT6H3w8eq0sU78OMxUw2G6tPLTm38ZwzO+iyiIlGKTLQ+bYWGKc277YDTvC05ookkQQ8h1e/kNutqIskYRVH6ywg2vWvjzh98vxG5Rt4OF78WNHi989+FnmXDiFHIyHHusUWqqfPBgXJ7zZrz9u/3zeXJYQlVLwePWRNjzevkN+nl9XHAU4fT68/zIn8397dNLfjL1nH5EL1wa3D6Q6tl4kDl8YuaqeNpJ5/xAUnOH209Kp3NVd+9ecDE1DBIn54C9o1v1rjW+3y1s0LVG4JMiLP/ovNeayty518pPTc+8In9cXm9u3Y/mLpwrT3Y+28+++GKufuPgueXx3eEP5774O5+rTUmzP73e/ejGF/PvVCVb7Pz1dt+yn+rlN+jdR4FDinB6fSmqOyXbis6Pe+WL9g+r61u3Huqpi5foMNi8na7Uat7RYanY3AqvLrX/YWd5Ots+zP64889PHp36Ta3THg+bjaeW/VSvcJ3eawQOKcLK64tHd5LZU2196/7Hs8+Hfzrz2v5eM5levby3s7rz7zjKn1+bHWncbvIrhc59OE/ma53t0RV5UH9SfKPWv9OYlFpNYS/Vz79PG3sjJiCY+dl30t2Z9Na299a9zbX5/ofVF5LRyDpTZ24+uDy6vV9YXcv1HjpzMzye9HoT13ROn+7/p/VqORx0B5Ozi+2ot73XF/Iyvfz79IvdARMQlV475z0u5nbr4dpkUE21NssrDksSmfndxmJpdK9wYTE4aNXWKkf7zcORl3OOpkqjncP5Wpn7B3uLq6Bhfa8r5Gd72et07VFklWD9+YrUqcjdrlsuiu3V8zXjsp1getLThfyeWy0Mus7LLzk7dwaDKJX1AqKw3cPMnD982i3V0hQFra6Slxnm36VXx+VuQjhGiGEglpihEpEDkCiMCrlOQsYkzszaMna3BxEBmqjaJAEbiBV2DANWlQ3s3FW6vjeySoDGAgMBk6oCbCAKIkCJoWpUVdz80oLu71vm2MoxEJEIEZMIQCBS1snUymX63ac3c0bxTUQEAhEAAqAKglgpl9HueS4lqlZAABMzTqgqVBX2aOnlRfp9/YYq4f+oKlQVx4iJGEqSWOOoFTCDYEUBIhDjBCsRKQO8dCaiX3tJmhXfQgEoAAKDCArVxCobQwQmtaJQ0DE8Q1AwOG779PmXy7DXEXcDjzIAAAAASUVORK5CYII=")          # ปุ่ม Backspace ตอนยืนชิลอยู่
BUTTON = _template("iVBORw0KGgoAAAANSUhEUgAAADAAAAAYCAAAAACZliEAAAAC+UlEQVQ4EWXBy29UdRzG4c/7O2emF8pYLkboBaFUChpFkWIpLQ0SjQZXujLxzzFx44b/QRdqdEEwuMCoTdAYFGM0VI3cEqCpVUoptEPPOd/Xaeuw8Xl0XMYgWsQjFsH/CU0RgFhn2gxmgzCiTVNhIdbYYDYYzAZhRJsmQQRrLAVrhA0GS4BsHtEkCVsujfPMBlsQGGSEJTvRpqnIjJ1qCZcloAhhCRtbyZHsRJumIslFuWmoQdyalUhVuFRnLopVlFKEInLadNxyvXdweO/m5bnpn7I8T82ye2Sks14szPxZociyFFVCbNAkju5d44e3ZHeunb/UUxW1oOOVlys156cvpo6sWdjhRJsmqdTRdWC4ur9U/bU8OHujc1fj97375u6l7TdvbR9o3Lt6Y9VJgGixJohoHNjDTMfO7vkYvfR198mBDxujvcVyfm3uybzWf3fm8kpdGESLjsHDx18bWfxix0ubrj149atPNr09/O6WU/trd5a+v7LnPhM9M2f/7pIxokXjeLX3hZPbz3UOd1xfOTl9pufNofdHXv9nuf7ENxd27RgYqV3+dK4LzDrrGBS9zx1vnO15pn67OTb9ee9bQ6dHT5xfGdh3+bf9zdWnG1c+nuvCbLAmoNw6+nyc6R+tbq5OXPiy79SO02NTnxVP7b678uzFS4f6b3801w0YAda4KbaOH8nP7j1082e/8+u3B4803zv8xg+xrWep2P3jLwd3z38w242xaLGOQtU1uG/bfKPz+tV0Il+ob1481/di1HxvgT3N+Wrzynd367LNOo1b2I2dfSuzC0tp69BjN5aai9rS1/Xg9kI22M8fD1ksk3CwTscqiSrltaLIHWSKIGWAy0p5zqoJBDYtRuMBclXZWV1RFe6MqkNRKIEjyASSMS0GHcVIrpwlB6BaWSQi5amMBBgbGdNi0BgIyVWerZbOUxR5Thl1KmwLMCIQAgKNGRKiTFlZUEtRKXOQksMy/wnEGqPxkA0yuIqakCsnRaYSEG1mjfkXASOEVkuS0BgAAAAASUVORK5CYII=")        # ปุ่ม "ยืนชิล" ในเมนู F4


def locate(img, template, need=0.85):
    """คืนจุดกึ่งกลางที่เจอ template หรือ None"""
    gray = cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2GRAY)
    _, score, _, (x, y) = cv2.minMaxLoc(cv2.matchTemplate(gray, template, cv2.TM_CCOEFF_NORMED))
    if score < need:
        return None
    return x + template.shape[1] // 2, y + template.shape[0] // 2


def goblin_alive(img):
    """img = แถบกลางบนจอ มีหลอดเลือดสีแดงของก็อบลินไหม"""
    b, g, r = (img[..., i].astype(np.int16) for i in range(3))
    columns = ((r > 110) & (r - g > 60) & (r - b > 60)).mean(axis=0) > 0.7
    return bool(columns[:14].any() and columns.sum() >= 8)


def find_warning(img):
    """img = ภาพรอบตัวละคร (สเกล 1080p, 1000x550) มีวงเวทสีเหลืองบนหัวไหม"""
    hsv = cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, (12, 100, 150), (36, 255, 255))
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
    blob = cv2.dilate(cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel), kernel)
    mask &= ~blob                                   # เหลือแต่เส้นบาง ตัดเปลวไฟก้อนใหญ่ออก
    if cv2.countNonZero(mask) < 500:
        return False
    circles = cv2.HoughCircles(cv2.GaussianBlur(mask, (5, 5), 1), cv2.HOUGH_GRADIENT, 1.2, 100,
                               param1=100, param2=12, minRadius=62, maxRadius=90)
    if circles is None:
        return False
    ys, xs = np.nonzero(mask)
    for cx, cy, r in circles[0][:6]:
        d = np.hypot(xs - cx, ys - cy)
        ring = np.abs(d - r) <= 6
        angles = ((np.arctan2(ys[ring] - cy, xs[ring] - cx) + math.pi) * 36 / (2 * math.pi)).astype(int)
        covered = len(np.unique(angles % 36)) / 36
        inside = (d < r * 0.4).sum() / (math.pi * (r * 0.4) ** 2)
        outside = ((d > r * 1.15) & (d < r * 1.45)).sum() / (math.pi * r * r * 0.78)
        if covered >= 0.5 and inside < 0.06 and outside < 0.06:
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


class GoblinBot:
    def __init__(self):
        self.reset()

    def reset(self):
        self.bar_at = self.spawn_at = self.guarded = -100.0
        self.next_cast = self.next_search = self.next_stand = 0.0
        self.no_hint, self.tries = None, 0
        self.turned = self.was_locked = False
        self.lock_at, self.casts = -100.0, 0

    def step(self, screen, user32, x, y, w, h):
        """ทำงานหนึ่งรอบ คืน (ชนิด, ข้อความ) หรือ None"""
        now, s = time.monotonic(), h / 1080
        ctypes.windll.kernel32.SetThreadExecutionState(3)   # กันจอดับตอน AFK
        mid = x + w / 2

        def grab(left, top, width, height):
            shot = np.asarray(screen.grab({"left": round(left), "top": round(y + top * s),
                                           "width": round(width * s), "height": round(height * s)}))
            return shot if s == 1 else cv2.resize(shot, (width, height))

        # 1) วงเหลืองบนหัว: สวนก่อนอย่างอื่น
        if now - self.guarded >= GUARD_GAP and find_warning(grab(mid - 500 * s, 200, 1000, 550)):
            hh.press(user32, GUARD)
            self.guarded = now
            self.next_cast = max(self.next_cast, now + 0.4)
            return "goblin", "เจอวงเหลือง กด Q"

        # 2) ล็อคอยู่ (หลอดเลือดก็อบลินขึ้น): คลิกซ้ายอย่างเดียว
        if goblin_alive(grab(mid - 146 * s, 58, 322, 6)):
            new_target = self.bar_at > 0 and now - self.bar_at > NEW_GAP
            self.bar_at = now
            if new_target and now - self.lock_at > 1.5:     # ถ้าเพิ่งกดล็อคเอง ห้ามกดซ้ำ (จะกลายเป็นปลดล็อค)
                hh.press(user32, LOCK)
                self.lock_at, self.next_cast = now, now + 0.3
                return "log", "ล็อคก็อบลินตัวใหม่"
        if now - self.bar_at < 0.6:
            fresh, self.was_locked, self.turned = not self.was_locked, True, False
            if now >= self.next_cast:
                keys = (None, 0x02, None, 0x03, None, 0x04) if SKILLS else (None,)
                key = keys[self.casts % len(keys)]
                self.casts += 1
                if key is None:
                    click(user32)
                else:
                    hh.press(user32, key)
                self.next_cast = now + CAST_EVERY
                return "goblin", "ล็อคก็อบลินแล้ว เริ่มตี" if fresh else ""
            return None
        self.was_locked = False
        if now - self.bar_at < 1.0:                 # หลอดเลือดกะพริบ อย่าเพิ่งกดล็อคซ้ำ
            return None

        # 3) ยังไม่ยืนชิล: เปิดเมนู F4
        if STAND:
            if locate(grab(mid - 160 * s, 850, 320, 55), HINT):
                self.no_hint, self.tries = None, 0
            else:
                self.no_hint = now if self.no_hint is None else self.no_hint
                if now - self.no_hint > 1.5 and now >= self.next_stand and self.tries < 3:
                    self.tries += 1
                    self.next_stand = now + 8
                    return self.stand(user32, grab, x + w - 470 * s, y + 250 * s, s)

        # 4) หมุนหาเฉพาะตอนป้ายบอกว่ามีมอนอยู่
        if locate(grab(mid - 180 * s, 1000, 280, 60), BANNER):
            self.spawn_at = now
        if now - self.spawn_at > 2.0 or now < self.next_search:
            return None
        if self.turned:
            hh.press(user32, LOCK)
            self.lock_at = now
            self.next_search = now + LOCK_WAIT
        else:
            turn(user32, SPIN)
            self.next_search = now + 0.2
        self.turned = not self.turned
        return None

    def stand(self, user32, grab, left, top, s):
        hh.press(user32, EMOTE)
        time.sleep(0.8)
        found = locate(grab(left, 250, 470, 650), BUTTON)
        if found:
            user32.SetCursorPos(round(left + found[0] * s), round(top + found[1] * s))
            time.sleep(0.2)
            click(user32)
            time.sleep(0.4)
        hh.press(user32, EMOTE)                     # ปิดเมนู
        time.sleep(0.4)
        return "log", "กด F4 ยืนชิลแล้ว" if found else "กด F4 แล้วไม่เจอปุ่มยืนชิล"
