"""อัปเดตจาก GitHub และทำงานกับหน้าต่างเกมที่อยู่เบื้องหลัง (พัฒนาโดย SOISOI)"""
import ctypes
import ctypes.wintypes as wt
import hashlib
import json
import shutil
import time
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
DEFAULT_REPO = "https://github.com/SOISOIEIEI/Auto2"


def local_version():
    try:
        return json.loads((HERE / "version.json").read_text("utf-8-sig"))["version"]
    except (OSError, ValueError, KeyError):
        return "0.0.0"


def repo_url():
    try:
        url = (HERE / "cloud.txt").read_text("utf-8-sig").strip().rstrip("/")
    except OSError:
        return DEFAULT_REPO
    return url or None


def base_url():
    url = repo_url()
    if not url:
        return None
    if url.startswith("https://github.com/"):
        url = url.removesuffix(".git").replace("github.com", "raw.githubusercontent.com") + "/main"
    return url + "/" if url.startswith("https://") else None


def fetch(url):
    req = urllib.request.Request(
        f"{url}?t={int(time.time())}",
        headers={"User-Agent": "SOISOI-Helper/1.2"},
    )
    with urllib.request.urlopen(req, timeout=10) as reply:
        return reply.read()


def check():
    """คืนข้อมูลเวอร์ชันใหม่ หรือ None ถ้าเป็นล่าสุดแล้ว"""
    base = base_url()
    if not base:
        return None
    info = json.loads(fetch(base + "version.json").decode("utf-8-sig"))
    number = lambda v: tuple(int(p) for p in v.split("."))
    return info if number(info["version"]) > number(local_version()) else None


def apply(info):
    base, new = base_url(), {}
    for name, digest in info["files"].items():
        if Path(name).name != name or not name.endswith(".py"):
            raise ValueError("ชื่อไฟล์ไม่ปลอดภัย: " + name)
        data = fetch(base + name)
        if hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest() != digest:
            raise ValueError(f"{name} ไม่ตรงกับ version.json ลองใหม่ในอีก 5 นาที")
        new[name] = data
    for name, data in new.items():          # โหลดครบและตรวจผ่านแล้วจึงเขียนทับ
        path = HERE / name
        if path.exists():
            shutil.copy2(path, f"{path}.bak")
        path.write_bytes(data)
    (HERE / "version.json").write_text(json.dumps(info, indent=2), "utf-8")


# ---------- หน้าต่างเกมเบื้องหลัง (Windows) ----------
class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [("biSize", wt.DWORD), ("biWidth", wt.LONG), ("biHeight", wt.LONG),
                ("biPlanes", wt.WORD), ("biBitCount", wt.WORD), ("rest", wt.DWORD * 6)]


def _dll():
    u, g = ctypes.WinDLL("user32"), ctypes.WinDLL("gdi32")
    p = ctypes.c_void_p
    for f, args, res in (
            (u.IsWindow, [p], wt.BOOL), (u.IsIconic, [p], wt.BOOL),
            (u.GetClientRect, [p, p], wt.BOOL), (u.GetDC, [p], p), (u.ReleaseDC, [p, p], ctypes.c_int),
            (u.PrintWindow, [p, p, wt.UINT], wt.BOOL),
            (u.PostMessageW, [p, wt.UINT, ctypes.c_size_t, ctypes.c_ssize_t], wt.BOOL),
            (g.CreateCompatibleDC, [p], p), (g.CreateCompatibleBitmap, [p, ctypes.c_int, ctypes.c_int], p),
            (g.SelectObject, [p, p], p), (g.DeleteObject, [p], wt.BOOL), (g.DeleteDC, [p], wt.BOOL),
            (g.GetDIBits, [p, p, wt.UINT, wt.UINT, p, p, wt.UINT], ctypes.c_int)):
        f.argtypes, f.restype = args, res
    return u, g


def grab_window(hwnd):
    """ภาพ BGRA ของหน้าต่างเกมแม้ถูกบังอยู่ คืน None ถ้าปิดหรือย่อ"""
    u, g = _dll()
    if not u.IsWindow(hwnd) or u.IsIconic(hwnd):
        return None
    rect = wt.RECT()
    u.GetClientRect(hwnd, ctypes.byref(rect))
    w, h = rect.right, rect.bottom
    if w <= 0 or h <= 0:
        return None
    dc = u.GetDC(hwnd)
    mem = g.CreateCompatibleDC(dc)
    bmp = g.CreateCompatibleBitmap(dc, w, h)
    old = g.SelectObject(mem, bmp)
    ok = u.PrintWindow(hwnd, mem, 3)
    g.SelectObject(mem, old)
    head = BITMAPINFOHEADER(40, w, -h, 1, 32)
    buf = ctypes.create_string_buffer(w * h * 4)
    ok = ok and g.GetDIBits(mem, bmp, 0, h, buf, ctypes.byref(head), 0)
    g.DeleteObject(bmp)
    g.DeleteDC(mem)
    u.ReleaseDC(hwnd, dc)
    return np.frombuffer(buf, np.uint8).reshape(h, w, 4) if ok else None


def post_key(hwnd):
    """ส่ง F ให้หน้าต่างเกมโดยตรง ไม่ไปโดนเกมที่กำลังเล่นอยู่"""
    u, _ = _dll()
    down = 1 | (0x21 << 16)
    u.PostMessageW(hwnd, 0x0100, 0x46, down)
    time.sleep(0.05)
    u.PostMessageW(hwnd, 0x0101, 0x46, down | 0xC0000000)


def focus(hwnd):
    """ดึงหน้าต่างขึ้นมาข้างหน้า คืน True ถ้าสำเร็จ"""
    u, k = ctypes.WinDLL("user32"), ctypes.WinDLL("kernel32")
    p = ctypes.c_void_p
    u.GetForegroundWindow.restype = p
    u.SetForegroundWindow.argtypes = [p]
    u.GetWindowThreadProcessId.argtypes = [p, p]
    mine = k.GetCurrentThreadId()
    other = u.GetWindowThreadProcessId(u.GetForegroundWindow(), None)
    u.AttachThreadInput(mine, other, True)
    u.SetForegroundWindow(hwnd)
    if u.GetForegroundWindow() != hwnd:      # Windows ไม่ยอมสลับ: แตะ Alt แล้วลองอีกครั้ง
        u.keybd_event(0x12, 0, 0, 0)
        u.keybd_event(0x12, 0, 2, 0)
        u.SetForegroundWindow(hwnd)
    u.AttachThreadInput(mine, other, False)
    time.sleep(0.15)
    return u.GetForegroundWindow() == hwnd
