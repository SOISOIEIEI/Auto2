"""SOISOI Helper: หน้าต่างรวมบอท (พัฒนาโดย SOISOI)"""
import base64
import ctypes
import ctypes.wintypes
import json
import math
import queue
import random
import subprocess
import sys
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, simpledialog

import cv2
import numpy as np

import extra_bot as ex
import fish_bot as fb
import goblin_bot as gob
import herb_helper as hh
import knot_bot as kb
import mandrake_bot as mb
import mushroom_bot as mu
import soisoi_cloud as cloud

BG, CARD, EDGE, YELLOW, INK = "#100E1F", "#1C1932", "#37315C", "#FFC933", "#F5F1E6"
MUTED, DIM, GREEN, WARN, LOGBG = "#E0DCF2", "#BCB5D8", "#6EE7A8", "#2A2231", "#171429"
VIOLET, PARCH, PARCH_INK, TRACK = "#A98BFF", "#EBDDB4", "#3A2A12", "#3B3660"
FONT = "Leelawadee UI"
CARDS = (
    ("fish", "ตกปลาอัตโนมัติ", "กด F เมื่อเข็มอยู่ในแถบเขียว", "เว้นขอบ", fb, "MARGIN", 0.05, 0.40, 0.01, "{:.2f}"),
    ("herb", "เก็บสมุนไพร", "เดินหาต้นเอง โปรแกรมกด F และ Space", "กดล่วงหน้า", hh, "LEAD", 0.0, 0.12, 0.005, "{:.3f} วิ"),
    ("mandrake", "เก็บรากแมนเดรก", "กด F ที่ต้น แล้วกด W A S D ตามลำดับ", "เว้นปุ่ม", mb, "KEY_DELAY", 0.03, 0.40, 0.01, "{:.2f} วิ"),
    ("mushroom", "เก็บเห็ดเรืองแสง", "กด W A S D Q E ตามลำดับ", "เว้นปุ่ม", mu, "KEY_DELAY", 0.03, 0.60, 0.01, "{:.2f} วิ"),
    ("knot", "เก็บหญ้าน็อตกราส", "กดเลข 1 2 3 4 ตามที่ขึ้นบนจอ", "เว้นปุ่ม", kb, "KEY_DELAY", 0.05, 0.60, 0.01, "{:.2f} วิ"),
    ("goblin", "ตีก็อบลิน", "ล็อคแล้วคลิกซ้าย · Q สวน · F4 ยืน", "คลิกทุก", gob, "CAST_EVERY", 0.4, 2.0, 0.1, "{:.1f} วิ"),
    ("q", "ออโต้กด Q", "กดเมื่อมีวงส้มรอบหัว", "พักหลังกด", ex, "COOLDOWN", 0.3, 1.5, 0.1, "{:.1f} วิ"),
    ("f6", "ตกปลา F6 + ขายปลา", "เปิดหน้าตกปลา (F6) ค้างไว้", "ขายที่", ex, "FULL", 0.5, 0.97, 0.01, "{:.0%}"),
)
# หมวดฟาร์ม: (รหัส, ชื่อแท็บ, บอทในหมวด)
TABS = (("fishing", "ตกปลา", ("fish", "f6")), ("plant", "พืช", ("herb", "knot")),
        ("roots", "เห็ด·ราก", ("mushroom", "mandrake")),
        ("combat", "ต่อสู้", ("goblin", "q")), ("news", "อัปเดต", ()))
WIDTH, HEIGHT, TAB_W = 300, 416, 55
SEEN = Path(__file__).with_name("seen_version.txt")
MAGIC = (YELLOW, VIOLET, "#FFF4C2")          # สีประกายเวท (ไม่ใช้แดง/เขียว กันบอทจับภาพผิด)


def _changelog():
    """รายการว่าแต่ละเวอร์ชันอัปอะไร อ่านจาก version.json"""
    try:
        return json.loads((cloud.HERE / "version.json").read_text("utf-8-sig")).get("changelog", [])
    except (OSError, ValueError):
        return []


def _photo(image):
    return tk.PhotoImage(data=base64.b64encode(cv2.imencode(".png", image)[1].tobytes()))


def _bgr(color):
    return tuple(int(color[i:i + 2], 16) for i in (5, 3, 1))


def _mix(a, b, t):
    """ผสมสี a ไปหา b ตามสัดส่วน t (0..1)"""
    pairs = ((int(a[i:i + 2], 16), int(b[i:i + 2], 16)) for i in (1, 3, 5))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in pairs)


def _star(x, y, r):
    """จุดของดาวประกายสี่แฉก"""
    k = r * 0.26
    return (x, y - r, x + k, y - k, x + r, y, x + k, y + k,
            x, y + r, x - k, y + k, x - r, y, x - k, y - k)


def _box(w, h, r, fill, back, edge=None):
    """กล่องมุมมนขอบเรียบ (วาดใหญ่ 4 เท่าแล้วย่อ)"""
    k = 4
    image = np.full((h * k, w * k, 3), _bgr(back), np.uint8)

    def rounded(inset, color):
        a, rr = inset * k, max(1, (r - inset) * k)
        x1, y1 = w * k - a - 1, h * k - a - 1
        cv2.rectangle(image, (a + rr, a), (x1 - rr, y1), color, -1)
        cv2.rectangle(image, (a, a + rr), (x1, y1 - rr), color, -1)
        for cx in (a + rr, x1 - rr):
            for cy in (a + rr, y1 - rr):
                cv2.circle(image, (cx, cy), rr, color, -1)

    if edge:
        rounded(0, _bgr(edge))
    rounded(1 if edge else 0, _bgr(fill))
    return _photo(cv2.resize(image, (w, h), interpolation=cv2.INTER_AREA))


def _sky(w, h):
    """ท้องฟ้ากลางคืนหลังหัวหน้าต่าง"""
    fade = np.linspace(0, 1, h)[:, None, None]
    top, bottom = np.array(_bgr("#2A2060"), float), np.array(_bgr(BG), float)
    image = np.repeat(top * (1 - fade) + bottom * fade, w, axis=1).astype(np.uint8)
    rng = np.random.default_rng(7)
    for _ in range(46):
        x, y = int(rng.integers(0, w)), int(rng.integers(0, h * 3 // 4))
        image[y, x] = _bgr(_mix("#2A2060", "#FFFFFF", float(rng.uniform(0.25, 0.7))))
    return _photo(image)


def _crest():
    """โลโก้ตราโรงเรียนเวทมนตร์ (ออกแบบเอง): โล่ ปราสาท และดาว"""
    n = 256
    image = np.zeros((n, n, 4), np.uint8)

    def poly(points, color):
        cv2.fillPoly(image, [np.array(points, np.int32)], (*_bgr(color), 255), cv2.LINE_AA)

    def shield(inset):
        left, right, top = 26 + inset, 230 - inset, 14 + inset
        side = [(right - (right - 128) * (t ** 2), 122 + (246 - inset * 1.4 - 122) * t)
                for t in np.linspace(0, 1, 24)]
        return [(left, top), (right, top)] + side + [(256 - x, y) for x, y in reversed(side)]

    poly(shield(0), "#FFC933")
    poly(shield(11), "#35246B")
    for left, right, top in ((66, 98, 112), (158, 190, 112), (108, 148, 88)):      # หอคอย
        poly([(left, 180), (left, top), (right, top), (right, 180)], "#F5F1E6")
        poly([(left - 7, top), ((left + right) // 2, top - 36), (right + 7, top)], "#A98BFF")
    poly([(66, 150), (190, 150), (190, 188), (66, 188)], "#F5F1E6")
    poly([(116, 188), (116, 168), (128, 156), (140, 168), (140, 188)], "#35246B")
    for x, y, r in ((62, 50, 15), (194, 50, 15), (128, 212, 17)):                  # ดาว
        poly([(int(a), int(b)) for a, b in zip(_star(x, y, r)[::2], _star(x, y, r)[1::2])], "#FFC933")
    return image


def _mascot_frames(size, count=24):
    """ตราลอยขึ้นลงและโยกตัว"""
    art = cv2.resize(_crest(), (size, size), interpolation=cv2.INTER_AREA)
    pad = max(8, size // 10)
    frames = []
    for i in range(count):
        phase = 2 * math.pi * i / count
        turn = cv2.getRotationMatrix2D((size / 2, size / 2), 4 * math.sin(phase), 1.0)
        turn[0, 2] += pad / 2
        turn[1, 2] += pad - (pad * 0.7) * (1 - math.cos(phase)) / 2
        frames.append(_photo(cv2.warpAffine(art, turn, (size + pad, size + pad), flags=cv2.INTER_LINEAR)))
    return frames


class App:
    def __init__(self, root):
        self.root, self.q = root, queue.Queue()
        self.on = {key: False for key, *_ in CARDS}
        self.count = {key: 0 for key, *_ in CARDS}
        self.paused, self.alive = False, True
        self.cards, self.photos, self.lines = {}, [], []
        self.tag, self.tab, self.tweens = (), 0, {}
        self.sparks, self.beat, self.last_trail, self.release = [], 0, (0, 0), 0
        fit = (root.winfo_screenheight() - 90) / HEIGHT
        self.s = max(0.9, min(root.winfo_fpixels("1i") / 96.0 * 1.3, fit, 2.4))     # ใหญ่ขึ้น 30%
        px = self.px

        version = cloud.local_version()
        root.title(f"SOISOI Helper v{version} - พัฒนาโดย SOISOI")
        root.configure(bg=BG)
        root.resizable(False, False)
        self.cv = tk.Canvas(root, width=px(WIDTH), height=px(HEIGHT), bg=BG, highlightthickness=0)
        self.cv.pack()

        self.make_header(version)

        # แท็บหมวดฟาร์ม มีแถบสีเหลืองเลื่อนตามแท็บที่เลือก
        bar = self.rect(12, 58, 276, 28, 9, CARD, BG)
        self.indicator = self.rect(12, 58, TAB_W, 28, 9, YELLOW, CARD)
        self.tab_text, self.dots = [], []
        for index, (_, label, _keys) in enumerate(TABS):
            x = 12 + index * TAB_W
            item = self.text(x + TAB_W / 2, 72, label, 11, BG if index == 0 else MUTED,
                             bold=True, anchor="center")
            dot = self.cv.create_oval(px(x + TAB_W - 11), px(62), px(x + TAB_W - 5), px(68),
                                      fill=GREEN, outline="", state="hidden")
            self.tab_text.append(item)
            self.dots.append(dot)

        def pick(event):                                     # กดตรงไหนของแท็บก็ได้
            self.show_tab(min(len(TABS) - 1, max(0, int((event.x - px(12)) // px(TAB_W)))))
        for item in (bar, self.indicator, *self.tab_text, *self.dots):
            self.cv.tag_bind(item, "<Button-1>", pick)
            self.cv.tag_bind(item, "<Enter>", lambda _e: self.cv.config(cursor="hand2"))
            self.cv.tag_bind(item, "<Leave>", lambda _e: self.cv.config(cursor=""))

        self.rect(12, 92, 276, 24, 8, WARN, BG, "#5A4A2C")
        self.status = self.text(22, 104, "กดเริ่ม แล้วสลับเข้าเกม", 11, "#FFD866", bold=True)

        cards = {card[0]: card for card in CARDS}
        for index, (name, _, keys) in enumerate(TABS):
            self.tag = ("page_" + name,)
            for row, key in enumerate(keys):
                self.make_card(124 + row * 90, *cards[key])
            if name == "news":
                self.make_news(124)
            if index:                                   # หน้าอื่นรออยู่ทางขวานอกจอ
                self.cv.move("page_" + name, px(WIDTH) * index, 0)
        self.tag = ()
        self.offset = [px(WIDTH) * i for i in range(len(TABS))]

        self.rect(12, 304, 276, 52, 8, LOGBG, BG)
        self.text(22, 315, "บันทึกการทำงาน", 10, bold=True)
        self.log_items = [self.text(22, 331 + i * 16, "", 10, MUTED) for i in range(2)]

        self.button(12, "ตรวจอัปเดต", self.check_update, YELLOW, BG, None)
        self.button(154, "ตั้งค่าคลาวด์", self.set_cloud, BG, INK, EDGE)
        self.text(150, 404, "F8 พัก/ทำต่อ  ·  F9 บันทึกภาพ  ·  F10 ปิด", 9, DIM, anchor="center")

        self.cv.bind("<Motion>", self.trail)        # ประกายจากปลายไม้กายสิทธิ์
        self.cv.bind("<Button-1>", lambda e: self.burst(e.x, e.y, 7, 2.0))

        try:                                        # แถบหัวหน้าต่างสีเข้มบน Windows
            root.update_idletasks()
            dark = ctypes.c_int(1)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                ctypes.windll.user32.GetParent(root.winfo_id()), 20, ctypes.byref(dark), 4)
        except (AttributeError, OSError):
            pass

        notes = _changelog()[:1]                    # เพิ่งอัปเดต: เปิดหน้าว่าอัปอะไรไปบ้าง
        stamp = json.dumps([version, notes], ensure_ascii=True)
        try:
            if SEEN.read_text("utf-8").strip() != stamp:
                raise OSError
        except OSError:
            root.after(600, lambda: self.show_tab(len(TABS) - 1))
            try:
                SEEN.write_text(stamp, "utf-8")
            except OSError:
                pass

        if cloud.base_url():
            self.check_update()
        root.protocol("WM_DELETE_WINDOW", self.close)
        threading.Thread(target=self.worker, daemon=True).start()
        self.poll()
        self.fx()

    # ---------- ชิ้นส่วนหน้าจอ ----------
    def px(self, value):
        return round(value * self.s)

    def rect(self, x, y, w, h, r, fill, back, edge=None):
        photo = _box(self.px(w), self.px(h), self.px(r), fill, back, edge)
        self.photos.append(photo)
        return self.cv.create_image(self.px(x), self.px(y), anchor="nw", image=photo, tags=self.tag)

    def text(self, x, y, text, size, color=INK, bold=False, anchor="w", family=None):
        family = family or FONT
        if size <= 11:                                   # ตัวเล็กให้อ่านง่ายขึ้น
            size += 1
        font = (family, -self.px(size), "bold") if bold else (family, -self.px(size))
        return self.cv.create_text(self.px(x), self.px(y), text=text, fill=color, font=font,
                                   anchor=anchor, tags=self.tag)

    def click(self, items, action):
        for item in items:
            self.cv.tag_bind(item, "<Button-1>", lambda _e: action())
            self.cv.tag_bind(item, "<Enter>", lambda _e: self.cv.config(cursor="hand2"))
            self.cv.tag_bind(item, "<Leave>", lambda _e: self.cv.config(cursor=""))

    def button(self, x, label, action, fill, color, edge):
        items = (self.rect(x, 362, 134, 28, 8, fill, BG, edge),
                 self.text(x + 67, 376, label, 11, color, bold=True, anchor="center"))
        self.click(items, action)

    def make_header(self, version):
        px = self.px
        sky = _sky(px(WIDTH), px(56))
        self.photos.append(sky)
        self.cv.create_image(0, 0, anchor="nw", image=sky)

        self.stars = []                                      # ดาวกะพริบ
        for i, (x, y, r) in enumerate(((8, 9, 3), (52, 49, 2.5), (178, 10, 3.5), (232, 46, 2.5),
                                       (294, 8, 3), (150, 50, 2), (116, 7, 2.5))):
            item = self.cv.create_polygon(*_star(px(x), px(y), px(r)), fill="#E8E0FF", outline="")
            self.stars.append((item, px(x), px(y), px(r), i * 1.7))

        self.candles = []                                    # เทียนลอย
        for x, y, phase in ((190, 27, 0.0), (207, 17, 2.1), (223, 31, 4.2)):
            wax = self.cv.create_rectangle(0, 0, 0, 0, fill="#E9DDBB", outline="")
            flame = self.cv.create_oval(0, 0, 0, 0, fill="#FFB84D", outline="#6B4A3A", width=px(2))
            core = self.cv.create_oval(0, 0, 0, 0, fill="#FFF6D0", outline="")
            self.candles.append((wax, flame, core, x, y, phase))
        self.move_candles()

        self.frames, self.tick = _mascot_frames(px(38)), 0
        self.mascot = self.cv.create_image(px(31), px(28), image=self.frames[0])
        self.root.iconphoto(True, self.frames[0])
        self.text(56, 21, "SOISOI Helper", 15, bold=True, family="Georgia")
        self.text(56, 40, "พัฒนาโดย SOISOI", 10, YELLOW)
        badge = (self.rect(240, 17, 48, 22, 8, CARD, BG, EDGE),
                 self.text(264, 28, "v" + version, 10, MUTED, anchor="center"))
        self.click(badge, lambda: self.show_tab(len(TABS) - 1))

    def tween(self, name, step, duration=0.22):
        """เรียก step(0..1) ต่อเนื่องแบบนุ่มนวล ถ้าสั่งซ้ำ อันเก่าจะหยุด"""
        token = self.tweens[name] = object()
        start = time.monotonic()

        def run():
            if not self.alive or self.tweens[name] is not token:
                return
            t = min(1.0, (time.monotonic() - start) / duration)
            step(1 - (1 - t) ** 3)
            if t < 1:
                self.root.after(15, run)
        run()

    def show_tab(self, index):
        if index == self.tab:
            return
        old, self.tab = self.tab, index
        for i, item in enumerate(self.tab_text):
            self.cv.itemconfig(item, fill=BG if i == index else MUTED)
        start = list(self.offset)
        goal = [self.px(WIDTH) * (i - index) for i in range(len(TABS))]
        left = self.cv.coords(self.indicator)[0]
        right = self.px(12 + index * TAB_W)

        def step(t):
            for i, (name, _, _keys) in enumerate(TABS):
                new = round(start[i] + (goal[i] - start[i]) * t)
                self.cv.move("page_" + name, new - self.offset[i], 0)
                self.offset[i] = new
            self.cv.coords(self.indicator, left + (right - left) * t, self.px(58))
        self.tween("page", step, 0.28)
        self.comet(old, index)
        if TABS[index][0] == "news":
            self.show_release(self.release)

    # ---------- หน้าอัปเดต (ม้วนกระดาษ) ----------
    def make_news(self, y):
        self.rect(14, y, 272, 174, 6, PARCH, BG, "#B8975A")
        for rod in (y, y + 167):
            self.rect(8, rod, 284, 7, 3, "#8A6A35", BG, "#C9A35C")
        self.news_title = self.text(150, y + 21, "", 13, PARCH_INK, bold=True, anchor="center")
        self.older = self.text(30, y + 20, "‹", 20, PARCH_INK, bold=True, anchor="center")
        self.newer = self.text(270, y + 20, "›", 20, PARCH_INK, bold=True, anchor="center")
        self.click((self.older,), lambda: self.show_release(self.release + 1))
        self.click((self.newer,), lambda: self.show_release(self.release - 1))
        self.news_rows = [self.text(24, y + 36, "", 11, PARCH_INK, anchor="nw") for _ in range(9)]
        for row in self.news_rows:
            self.cv.itemconfig(row, width=self.px(254))
        self.releases = _changelog()
        self.show_release(0)

    def show_release(self, index):
        if not self.releases:
            self.cv.itemconfig(self.news_title, text="ยังไม่มีข้อมูลอัปเดต")
            return
        last = len(self.releases) - 1
        self.release = min(last, max(0, index))
        release = self.releases[self.release]
        self.cv.itemconfig(self.news_title, text="เวอร์ชัน " + release.get("version", "") + " อัปอะไรบ้าง")
        faded = _mix(PARCH_INK, PARCH, 0.7)
        self.cv.itemconfig(self.older, fill=PARCH_INK if self.release < last else faded)
        self.cv.itemconfig(self.newer, fill=PARCH_INK if self.release else faded)

        rows = release.get("items", [])
        top, shown = self.px(124 + 36), []
        for i, item in enumerate(self.news_rows):
            self.cv.itemconfig(item, text="✦ " + rows[i] if i < len(rows) else "")
            if i >= len(rows):
                continue
            self.cv.coords(item, self.cv.coords(item)[0], top)
            bottom = self.cv.bbox(item)[3]
            if bottom > self.px(124 + 166):              # ยาวเกินกระดาษ
                self.cv.itemconfig(item, text="")
                if shown:
                    self.cv.itemconfig(shown[-1], text="✦ และอื่น ๆ")
                break
            shown.append(item)
            top = bottom

        for i, item in enumerate(shown):                 # หมึกค่อย ๆ ปรากฏทีละบรรทัด
            self.cv.itemconfig(item, fill=PARCH)

            def write(i=i, item=item):
                if self.alive:
                    self.tween(f"ink{i}", lambda t: self.cv.itemconfig(
                        item, fill=_mix(PARCH, PARCH_INK, t)), 0.35)
            self.root.after(120 + i * 90, write)

    def make_card(self, y, key, title, detail, label, module, name, low, high, step, fmt):
        card = self.cards[key] = {}
        card["off"] = _box(self.px(276), self.px(84), self.px(11), CARD, BG, EDGE)
        card["on"] = _box(self.px(276), self.px(84), self.px(11), CARD, BG, YELLOW)
        card["bg"] = self.cv.create_image(self.px(12), self.px(y), anchor="nw", image=card["off"],
                                          tags=self.tag)
        self.text(24, y + 18, title, 13, bold=True)
        self.text(24, y + 37, detail, 10, MUTED)
        card["knob"], card["frames"] = 0, []
        for i in range(7):                            # ภาพสวิตช์ทีละขั้น ไว้ทำแอนิเมชัน
            t = i / 6
            off, on = _bgr(TRACK), _bgr(YELLOW)
            color = tuple(int(a + (b - a) * t) for a, b in zip(off, on))
            image = np.full((20 * 4, 40 * 4, 3), _bgr(CARD), np.uint8)
            for cx in (40, 120):
                cv2.circle(image, (cx, 40), 39, color, -1)
            cv2.rectangle(image, (40, 1), (120, 79), color, -1)
            cv2.circle(image, (int(40 + 80 * t), 40), 30, (255, 255, 255), -1)
            card["frames"].append(_photo(cv2.resize(image, (self.px(40), self.px(20)),
                                                    interpolation=cv2.INTER_AREA)))
        card["switch"] = self.cv.create_image(self.px(256), self.px(y + 18), image=card["frames"][0],
                                              tags=self.tag)
        self.click((card["switch"],), lambda: self.toggle(key))

        self.text(24, y + 56, label, 10, MUTED)
        x0, x1, cy = self.px(88), self.px(220), self.px(y + 56)
        width = self.px(4)
        track = self.cv.create_line(x0, cy, x1, cy, width=width, fill=TRACK, capstyle="round",
                                    tags=self.tag)
        fill = self.cv.create_line(x0, cy, x0, cy, width=width, fill=YELLOW, capstyle="round",
                                   tags=self.tag)
        knob_photo = _box(self.px(13), self.px(13), self.px(6), YELLOW, CARD)
        self.photos.append(knob_photo)
        knob = self.cv.create_image(x0, cy, image=knob_photo, tags=self.tag)
        shown = self.text(276, y + 56, "", 10, bold=True, anchor="e")

        def set_value(value):
            value = min(high, max(low, round(value / step) * step))
            setattr(module, name, value)
            left = self.cv.coords(track)[0]           # ตำแหน่งจริง (หน้าอาจถูกเลื่อน)
            x = left + (x1 - x0) * (value - low) / (high - low)
            self.cv.coords(fill, left, cy, x, cy)
            self.cv.coords(knob, x, cy)
            self.cv.itemconfig(shown, text=fmt.format(value))

        def drag(event):
            set_value(low + (high - low) * (event.x - self.cv.coords(track)[0]) / (x1 - x0))

        for item in (track, fill, knob):
            self.cv.tag_bind(item, "<Button-1>", drag)
            self.cv.tag_bind(item, "<B1-Motion>", drag)
        set_value(getattr(module, name))
        card["info"] = self.text(24, y + 73, "พร้อมใช้งาน", 10, DIM)
        if key == "goblin":                               # ปุ่มเลือกใช้สกิล 1-3
            pill = self.rect(146, y + 8, 82, 20, 8, CARD, CARD, EDGE)
            self.skill_text = self.text(187, y + 18, "สกิล 1-3: ปิด", 9, MUTED, anchor="center")
            self.click((pill, self.skill_text), self.toggle_skills)

    def toggle_skills(self):
        gob.SKILLS = not gob.SKILLS
        self.cv.itemconfig(self.skill_text, text="สกิล 1-3: " + ("เปิด" if gob.SKILLS else "ปิด"),
                           fill=YELLOW if gob.SKILLS else MUTED)

    def refresh(self, key):
        card, on = self.cards[key], self.on[key]
        self.cv.itemconfig(card["bg"], image=card["on" if on else "off"])
        start, goal = card["knob"], 6 if on else 0

        def step(t):
            card["knob"] = round(start + (goal - start) * t)
            self.cv.itemconfig(card["switch"], image=card["frames"][card["knob"]])
        self.tween(key, step, 0.16)
        text = "● กำลังทำงาน" if on else "พร้อมใช้งาน"
        if self.count[key]:
            text += f" · กดแล้ว {self.count[key]} ครั้ง"
        self.cv.itemconfig(card["info"], text=text, fill=GREEN if on else DIM)
        for dot, (_, _, keys) in zip(self.dots, TABS):       # จุดเขียวบนแท็บที่มีบอททำงาน
            active = any(self.on[k] for k in keys)
            self.cv.itemconfig(dot, state="normal" if active else "hidden")

    def toggle(self, key):
        self.on[key] = not self.on[key]
        other = {"mushroom": "mandrake", "mandrake": "mushroom"}.get(key)
        if self.on[key] and other and self.on[other]:      # ใช้หน้าต่างแบบเดียวกัน เปิดได้ทีละอัน
            self.on[other] = False
            self.refresh(other)
        self.refresh(key)
        x, y = self.cv.coords(self.cards[key]["switch"])
        if self.on[key]:                                     # ร่ายคาถาเปิดบอท
            self.ring(x, y, YELLOW, self.px(46))
            self.ring(x, y, VIOLET, self.px(30))
            self.burst(x, y, 20, 3.6)
            self.word(x - self.px(48), y, "Lumos!", "#FFE9A3")
        else:
            self.ring(x, y, VIOLET, self.px(22))
            self.word(x - self.px(40), y, "Nox", VIOLET)

    # ---------- เอฟเฟกต์เวทมนตร์ ----------
    def spawn(self, kind, item, x, y, color, size, vx=0.0, vy=0.0, life=18, gravity=0.0):
        self.sparks.append(dict(kind=kind, item=item, x=x, y=y, color=color, size=size,
                                vx=vx, vy=vy, life=life, gravity=gravity, age=0))
        while len(self.sparks) > 90:                         # จำกัดจำนวน ไม่ให้กินเครื่อง
            self.cv.delete(self.sparks.pop(0)["item"])

    def spark(self, x, y, color, size, vx=0.0, vy=0.0, life=18, gravity=0.12):
        # state="disabled" = ประกายไม่บังการคลิก
        item = self.cv.create_polygon(*_star(x, y, size), fill=color, outline="", state="disabled")
        self.spawn("star", item, x, y, color, size, vx, vy, life, gravity)

    def burst(self, x, y, count, speed):
        for i in range(count):
            angle = 2 * math.pi * i / count + random.uniform(-0.2, 0.2)
            v = self.s * speed * random.uniform(0.5, 1.0)
            self.spark(x, y, random.choice(MAGIC), self.px(random.uniform(2.5, 5)),
                       math.cos(angle) * v, math.sin(angle) * v, random.randint(14, 24))

    def ring(self, x, y, color, radius):
        item = self.cv.create_oval(x, y, x, y, outline=color, width=self.px(2), state="disabled")
        self.spawn("ring", item, x, y, color, radius, life=14)

    def word(self, x, y, text, color):
        item = self.cv.create_text(x, y, text=text, fill=color, state="disabled",
                                   font=("Georgia", -self.px(13), "bold italic"))
        self.spawn("word", item, x, y, color, 0, vy=-self.s * 0.7, life=26)

    def comet(self, old, new):
        """ลูกไฟเวทพุ่งจากแท็บเดิมไปแท็บใหม่"""
        x0, x1 = (self.px(12 + i * TAB_W + TAB_W / 2) for i in (old, new))
        y = self.px(72)

        def step(t):
            x, cy = x0 + (x1 - x0) * t, y - self.px(30) * 4 * t * (1 - t)
            for _ in range(2):
                self.spark(x, cy, random.choice(MAGIC), self.px(random.uniform(3, 5.5)),
                           random.uniform(-0.6, 0.6), random.uniform(-0.3, 0.8), 14, 0.05)
            if t >= 1:
                self.burst(x1, y, 12, 2.8)
        self.tween("comet", step, 0.34)

    def trail(self, event):
        if math.hypot(event.x - self.last_trail[0], event.y - self.last_trail[1]) < self.px(9):
            return
        self.last_trail = (event.x, event.y)
        self.spark(event.x + self.px(7), event.y + self.px(9), random.choice(MAGIC),
                   self.px(random.uniform(2, 4)), random.uniform(-0.4, 0.4), 0.2, 16, 0.06)

    def move_candles(self):
        px = self.px
        for wax, flame, core, x, y, phase in self.candles:
            top = y + 2.5 * math.sin(self.beat * 0.07 + phase)
            tall = 8 + random.uniform(-1, 1)
            self.cv.coords(wax, px(x - 2), px(top), px(x + 2), px(top + 14))
            self.cv.coords(flame, px(x - 3), px(top - tall), px(x + 3), px(top))
            self.cv.coords(core, px(x - 1), px(top - 5), px(x + 1), px(top - 1))

    def fx_live(self):
        """เล่นเอฟเฟกต์เฉพาะตอนจำเป็น: บอททำงานและผู้เล่นอยู่ในเกม = หยุด เพื่อให้บอทกดตรงจังหวะ"""
        if self.root.state() == "iconic":
            return False
        if not any(self.on.values()):
            return True
        try:
            return self.root.focus_displayof() is not None
        except KeyError:                                     # เกิดได้ตอนมีกล่องข้อความเด้ง
            return True

    def fx(self):
        if not self.alive:
            return
        live = self.fx_live()
        if live:
            self.beat += 1
            self.ambient()
            self.move_sparks()
        else:
            for spark in self.sparks:
                self.cv.delete(spark["item"])
            self.sparks = []
        self.root.after(33 if live else 250, self.fx)

    def ambient(self):
        for item, x, y, r, phase in self.stars:
            self.cv.coords(item, *_star(x, y, r * (0.6 + 0.4 * math.sin(self.beat * 0.11 + phase))))
        self.move_candles()
        if self.beat % 3 == 0:
            self.tick = (self.tick + 1) % len(self.frames)
            self.cv.itemconfig(self.mascot, image=self.frames[self.tick])
        if self.beat % 3:
            return
        for key in TABS[self.tab][2]:                        # ประกายวิ่งรอบการ์ดที่เปิดอยู่
            if not self.on[key]:
                continue
            x, y = self.cv.coords(self.cards[key]["bg"])
            w, h = self.px(276) - 1, self.px(84) - 1
            d = (self.beat * self.px(5)) % (2 * (w + h))
            if d < w:
                point = (x + d, y)
            elif d < w + h:
                point = (x + w, y + d - w)
            elif d < 2 * w + h:
                point = (x + w - (d - w - h), y + h)
            else:
                point = (x, y + h - (d - 2 * w - h))
            self.spark(*point, "#FFE9A3", self.px(4.5), life=16, gravity=0.0)

    def move_sparks(self):
        keep = []
        for p in self.sparks:
            p["age"] += 1
            t = p["age"] / p["life"]
            if t >= 1:
                self.cv.delete(p["item"])
                continue
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["vy"] += p["gravity"]
            color = _mix(p["color"], BG, t * t)
            if p["kind"] == "star":
                self.cv.coords(p["item"], *_star(p["x"], p["y"], p["size"] * (1 - 0.6 * t)))
                self.cv.itemconfig(p["item"], fill=color)
            elif p["kind"] == "ring":
                r = self.px(6) + p["size"] * t
                self.cv.coords(p["item"], p["x"] - r, p["y"] - r, p["x"] + r, p["y"] + r)
                self.cv.itemconfig(p["item"], outline=color)
            else:
                self.cv.coords(p["item"], p["x"], p["y"])
                self.cv.itemconfig(p["item"], fill=color)
            keep.append(p)
        self.sparks = keep

    def add_log(self, text):
        line = time.strftime("%H:%M:%S · ") + text
        self.lines = [line] + self.lines[:1]
        for item, value in zip(self.log_items, self.lines):
            self.cv.itemconfig(item, text=value)
            while len(value) > 12 and self.cv.bbox(item)[2] - self.cv.bbox(item)[0] > self.px(256):
                value = value[:-1]
                self.cv.itemconfig(item, text=value + "…")

    def poll(self):
        if not self.alive:
            return
        while not self.q.empty():
            kind, text = self.q.get()
            if kind == "update":
                news = text.get("changelog") or [{}]
                detail = "".join("\n• " + row for row in news[0].get("items", []))
                if messagebox.askyesno("มีอัปเดต", f"ติดตั้งเวอร์ชัน {text['version']} ไหม{detail}"):
                    self.background(lambda info=text: self.install(info))
                continue
            if kind == "restart":
                subprocess.Popen([sys.executable, str(cloud.HERE / "soisoi_app.py")], cwd=str(cloud.HERE))
                return self.close()
            if kind == "quit":
                return self.close()
            if kind == "status":
                self.cv.itemconfig(self.status, text=text)
                continue
            if kind in self.count:
                self.count[kind] += 1
                self.refresh(kind)
            if text:
                self.add_log(text)
        self.root.after(100, self.poll)

    def set_cloud(self):
        current = cloud.repo_url() or cloud.DEFAULT_REPO
        url = simpledialog.askstring(
            "คลาวด์",
            "วางลิงก์ GitHub repo ของคุณ",
            initialvalue=current,
            parent=self.root,
        )
        if url:
            clean = url.strip().rstrip("/")
            if not clean.startswith("https://"):
                self.add_log("ลิงก์คลาวด์ต้องขึ้นต้นด้วย https://")
                return
            (cloud.HERE / "cloud.txt").write_text(clean, "utf-8")
            self.add_log(f"ตั้งคลาวด์เป็น {clean}")
            self.check_update()

    def background(self, job):
        def run():
            try:
                job()
            except Exception as error:
                self.q.put(("log", f"อัปเดตไม่สำเร็จ: {error}"))
        threading.Thread(target=run, daemon=True).start()

    def check_update(self):
        if not cloud.base_url():
            return self.add_log("ยังไม่ได้ตั้งลิงก์คลาวด์")

        def job():
            info = cloud.check()
            self.q.put(("update", info) if info else ("log", "เป็นเวอร์ชันล่าสุดแล้ว"))
        self.background(job)

    def install(self, info):
        cloud.apply(info)
        self.q.put(("restart", ""))

    def close(self):
        self.alive = False
        self.root.destroy()

    def worker(self):
        try:
            self.run_bots()
        except Exception as error:                       # แสดงข้อผิดพลาดใน UI
            self.q.put(("log", f"โปรแกรมหยุดทำงาน: {error}"))
            self.q.put(("status", "เกิดข้อผิดพลาด ปิดแล้วเปิดใหม่"))

    def catch_fish(self, screen, user32, game):
        """เกมอยู่หน้าแล้ว: ดูจากจอจริง กด F เมื่อเข็มอยู่ในแถบเขียว"""
        fisher = fb.Fisher()
        start = last = time.monotonic()
        while time.monotonic() - start < 6 and user32.GetForegroundWindow() == game:
            _, (x, y, w, h) = fb.foreground_window(user32)
            region, s = fb.bar_region(x, y, w, h)
            found = fb.detect(np.asarray(screen.grab(region)), s)
            now = time.monotonic()
            if fisher.update(found, now):
                fb.press_f(user32)
                time.sleep(0.2)
                return True
            if found:
                last = now
            elif now - last > 1.0:
                break
            time.sleep(0.005)
        return False

    def run_bots(self):
        import mss
        import mss.tools

        user32 = ctypes.windll.user32
        user32.GetForegroundWindow.restype = ctypes.wintypes.HWND
        held, status, game = {}, None, None

        def tapped(vk):
            down = bool(user32.GetAsyncKeyState(vk) & 0x8000)
            was, held[vk] = held.get(vk, False), down
            return down and not was

        fisher, cutter = fb.Fisher(), hh.Cutter()
        last_bar = last_f = retry_at = 0.0
        goblin = gob.GoblinBot()
        mandrake = mb.Solver()
        mushroom = mu.Solver()
        knot = kb.Solver()
        guard, panel_fisher = ex.AutoQ(), ex.PanelFisher()

        with mss.mss() as screen:
            while self.alive:
                title, (x, y, w, h) = fb.foreground_window(user32)
                in_game = hh.GAME_TITLE.lower() in title.lower() and h > 0
                quit_key, pause_key = tapped(0x79), tapped(0x77)
                if in_game:                               # ปุ่มลัดมีผลเฉพาะตอนอยู่ในเกม
                    game = user32.GetForegroundWindow()
                    if quit_key:
                        self.q.put(("quit", ""))
                        return
                    if pause_key:
                        self.paused = not self.paused
                active = any(self.on.values())
                new = ("พักอยู่ กด F8 เพื่อทำต่อ" if self.paused else
                       "กดเริ่ม แล้วสลับเข้าเกม" if not active else
                       "กำลังทำงานในเกม" if in_game else
                       "เกมถูกย่ออยู่ ทำงานเบื้องหลังไม่ได้" if game and user32.IsIconic(game) else
                       "เฝ้าตกปลาเบื้องหลัง" if game and self.on["fish"] else "รอสลับเข้าหน้าต่างเกม")
                if new != status:
                    status = new
                    self.q.put(("status", new))
                if not self.on["fish"] or self.paused:
                    fisher.reset()
                if not self.on["herb"] or self.paused:
                    cutter.reset()

                if not self.on["goblin"]:
                    goblin.reset()
                if not self.on["mandrake"] or self.paused:
                    mandrake.reset()
                if not self.on["mushroom"] or self.paused:
                    mushroom.reset()
                if not self.on["knot"] or self.paused:
                    knot.reset()

                if in_game and tapped(0x78):
                    shot = screen.grab({"left": x, "top": y, "width": w, "height": h})
                    path = Path(__file__).with_name("debug.png")
                    mss.tools.to_png(shot.rgb, shot.size, output=str(path))
                    self.q.put(("log", "บันทึก debug.png แล้ว"))

                if not in_game and game and self.on["fish"] and not self.paused:
                    shot = cloud.grab_window(game)
                    if shot is not None and time.monotonic() >= retry_at:
                        r, s = fb.bar_region(0, 0, shot.shape[1], shot.shape[0])
                        crop = shot[r["top"]:r["top"] + r["height"], r["left"]:r["left"] + r["width"]]
                        if shot[::16, ::16, :3].max() < 8:
                            self.q.put(("log", "เบื้องหลัง: ได้ภาพดำ ลองตั้งเกมเป็น borderless"))
                            retry_at = time.monotonic() + 30
                        elif fb.detect(crop, s):
                            previous = user32.GetForegroundWindow()
                            if not cloud.focus(game):
                                self.q.put(("log", "เบื้องหลัง: สลับไปหน้าเกมไม่ได้ ลอง Run as administrator"))
                                retry_at = time.monotonic() + 3
                            elif self.catch_fish(screen, user32, game):
                                self.q.put(("fish", "ตกปลาเบื้องหลัง: สลับมากด F แล้ว"))
                                retry_at = time.monotonic() + 3
                            else:
                                self.q.put(("log", "เบื้องหลัง: สลับมาแล้วแต่กดไม่ทัน/ไม่เจอแถบ"))
                                retry_at = time.monotonic() + 8
                            cloud.focus(previous)
                            fisher.reset()
                    time.sleep(0.05)
                    continue

                if self.paused or not in_game or not active:
                    time.sleep(0.05)
                    continue

                if self.on["fish"]:
                    region, s = fb.bar_region(x, y, w, h)
                    if fisher.update(fb.detect(np.asarray(screen.grab(region)), s), time.monotonic()):
                        fb.press_f(user32)
                        self.q.put(("fish", "ตกปลา: กด F"))

                if not self.on["f6"]:
                    panel_fisher.reset()
                for key, bot in (("q", guard), ("f6", panel_fisher)):
                    if self.on[key]:
                        result = bot.step(screen, user32, x, y, w, h)
                        if result:
                            self.q.put(result)
                            if key == "q":                 # กันบอทก็อบลินกด Q ซ้ำ
                                goblin.guarded = time.monotonic()

                wasd = (("mandrake", mb, mandrake, "แมนเดรก") if self.on["mandrake"] else
                        ("mushroom", mu, mushroom, "เห็ดเรืองแสง") if self.on["mushroom"] else None)
                if wasd:                               # หน้าต่างกดปุ่มเปิดอยู่: ทำอย่างเดียว
                    kind, module, solver, label = wasd
                    s = h / 1080
                    row = np.asarray(screen.grab({
                        "left": round(x + w / 2 - 260 * s), "top": round(y + 555 * s),
                        "width": round(520 * s), "height": round(75 * s)}))
                    found = module.read_keys(row if s == 1 else cv2.resize(row, (520, 75)))
                    if found:
                        key = solver.update(found, time.monotonic())
                        if key:
                            hh.press(user32, module.SCAN[key])
                            self.q.put((kind, f"{label}: กด {key}"))
                        last_bar = time.perf_counter()
                        time.sleep(0.01)
                        continue
                    solver.reset()

                if self.on["knot"]:
                    area = np.asarray(screen.grab({
                        "left": round(x + w / 2 - 0.4 * h), "top": round(y + 0.2 * h),
                        "width": round(0.8 * h), "height": round(0.7 * h)}))
                    found = kb.find_number(area)
                    if found:
                        key = knot.update(found, time.monotonic())
                        if key:
                            hh.press(user32, kb.SCAN[key])
                            self.q.put(("knot", f"หญ้าน็อตกราส: กด {key}"))
                        last_bar = time.perf_counter()
                        time.sleep(0.01)
                        continue
                    knot.miss(time.monotonic())

                if any(self.on[k] for k in ("herb", "mandrake", "mushroom", "knot")):
                    s = h / 1080
                    mid = x + w / 2

                    def grab(dx, top, width, height):
                        return np.asarray(screen.grab({
                            "left": round(mid + dx * s), "top": round(y + top * s),
                            "width": round(width * s), "height": round(height * s)}))

                    bar = hh.find_bar(grab(-218, 560, 436, 20), s) if self.on["herb"] else None
                    now = time.perf_counter()
                    if bar:
                        last_bar = now
                        if cutter.update(bar, now):
                            hh.press(user32, 0x39)
                            self.q.put(("herb", "สมุนไพร: กด Space"))
                    elif now - last_bar > 0.4:
                        cutter.reset()
                        if now - last_f > 1.5:
                            area = grab(-480, 270, 960, 630)
                            if s != 1:
                                area = cv2.resize(area, (960, 630))
                            if hh.find_collect(area):
                                hh.press(user32, 0x21)
                                last_f = now
                                kind = next(k for k in ("herb", "mandrake", "mushroom", "knot") if self.on[k])
                                self.q.put((kind, "กด F เก็บ"))

                if self.on["goblin"]:                  # เฉพาะตอนเกมอยู่หน้าจอ
                    result = goblin.step(screen, user32, x, y, w, h)
                    if result:
                        self.q.put(result)
                        if "กด Q" in result[1]:
                            guard.ready = time.monotonic() + ex.COOLDOWN
                        if result[0] == "goblin_stop":
                            goblin.reset()
                            time.sleep(0.3)
                time.sleep(0.001)


if __name__ == "__main__":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except (AttributeError, OSError):
        pass
    window = tk.Tk()
    App(window)
    window.mainloop()
