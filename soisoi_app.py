"""SOISOI Helper: หน้าต่างรวมบอทตกปลาและตัวช่วยเก็บสมุนไพร (ธีมฮัฟเฟิลพัฟ)
พัฒนาโดย SOISOI
"""
import base64
import ctypes
import ctypes.wintypes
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

import fish_bot as fb
import goblin_bot as gob
import herb_helper as hh
import soisoi_cloud as cloud

# ---------- พาเลตสีธีมฮัฟเฟิลพัฟ (Warm Obsidian & Honey Gold) ----------
BG_DARK = "#14100b"
HERO_TOP = "#2d2315"
HERO_BOT = "#1c160e"
CARD_IDLE = "#221b12"
CARD_ACTIVE = "#2b2214"
CARD_RECESS = "#15110c"
GOLD = "#f2c144"
GOLD_SOFT = "#ffd972"
GOLD_DEEP = "#b58522"
GOLD_RIM_IDLE = "#4a391e"
CREAM = "#fff2cb"
TEXT_MUTED = "#c8ba98"
TEXT_DIM = "#8c7e5e"
SHADOW = "#0b0805"
EMERALD = "#5dd39e"
AMBER = "#f5a623"

FONT_DISPLAY = "Palatino Linotype"
FONT_THAI = "Leelawadee UI"

# ฝังภาพน้องแบดเจอร์และตราสัญลักษณ์บ้านไว้ในไฟล์เดียว เพื่อให้ Auto-Update จาก GitHub ทำงานได้สมบูรณ์
MASCOT_B64 = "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"
CREST_B64 = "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"


def _hex_bgr(h):
    h = h.lstrip("#")
    return np.array([int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)], dtype=np.float32)


def _hex_rgb(h):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _lerp_hex(c1, c2, t):
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = _hex_rgb(c1)
    r2, g2, b2 = _hex_rgb(c2)
    return f"#{round(r1 + (r2 - r1) * t):02x}{round(g1 + (g2 - g1) * t):02x}{round(b1 + (b2 - b1) * t):02x}"


def _to_photo(bgra_or_bgr):
    ok, buf = cv2.imencode(".png", bgra_or_bgr)
    if not ok:
        raise RuntimeError("PNG encode failed")
    return tk.PhotoImage(data=base64.b64encode(buf.tobytes()))


def _decode_b64_bgr(b64_str):
    raw = np.frombuffer(base64.b64decode(b64_str), np.uint8)
    return cv2.imdecode(raw, cv2.IMREAD_COLOR)


def _rounded_mask(w, h, r, pad=0):
    mask = np.zeros((h, w), dtype=np.uint8)
    x0, y0 = pad, pad
    x1, y1 = w - pad - 1, h - pad - 1
    r = max(1, min(r, (x1 - x0) // 2, (y1 - y0) // 2))
    cv2.rectangle(mask, (x0 + r, y0), (x1 - r, y1), 255, -1)
    cv2.rectangle(mask, (x0, y0 + r), (x1, y1 - r), 255, -1)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        cv2.circle(mask, (cx, cy), r, 255, -1, cv2.LINE_AA)
    return mask


def _render_rounded_card(w, h, radius, top_hex, bot_hex, rim_hex, outer_hex=BG_DARK,
                         rim_px=1.5, shadow_px=5, scarf=False, top_glow=False,
                         transparent_outer=False, ss=2):
    """เรนเดอร์การ์ดขอบมนแบบ Anti-aliased พร้อมเงา ไล่เฉดสี และลายผ้าพันคอฮัฟเฟิลพัฟ"""
    W, H = int(w * ss), int(h * ss)
    R = int(radius * ss)
    sh = int(shadow_px * ss)
    rim = max(1, round(rim_px * ss))

    canvas = np.zeros((H, W, 3), dtype=np.float32)
    alpha_out = np.zeros((H, W), dtype=np.float32)
    if not transparent_outer:
        canvas[:] = _hex_bgr(outer_hex)
        alpha_out[:] = 1.0

    # Soft drop shadow
    if sh > 0:
        sm = np.zeros((H, W), dtype=np.float32)
        inner_sm = _rounded_mask(W - sh * 2, H - sh * 2, R, pad=0)
        sy = min(sh + int(2 * ss), H - inner_sm.shape[0])
        sx = sh
        sm[sy:sy + inner_sm.shape[0], sx:sx + inner_sm.shape[1]] = inner_sm.astype(np.float32) / 255.0
        sm = cv2.GaussianBlur(sm, (0, 0), sigmaX=max(1.0, sh * 0.55)) * 0.65
        canvas = canvas * (1.0 - sm[..., None]) + _hex_bgr(SHADOW) * sm[..., None]
        if transparent_outer:
            alpha_out = np.maximum(alpha_out, sm)

    # Card area bounds
    ox, oy = sh, max(1, sh // 2)
    cw, ch = W - sh * 2, H - sh - oy - max(1, sh // 3)
    outer_m = _rounded_mask(cw, ch, R)
    inner_m = _rounded_mask(cw, ch, max(1, R - rim), pad=rim)

    # Vertical gradient fill
    t = np.linspace(0.0, 1.0, ch, dtype=np.float32)[:, None, None]
    grad = _hex_bgr(top_hex)[None, None, :] * (1.0 - t) + _hex_bgr(bot_hex)[None, None, :] * t
    grad = np.repeat(grad, cw, axis=1)

    if top_glow:
        yy, xx = np.mgrid[0:ch, 0:cw].astype(np.float32)
        # Warm honey ambient spotlight behind mascot & crest
        d1 = ((xx - cw * 0.84) / (cw * 0.30)) ** 2 + ((yy - ch * 0.48) / (ch * 0.58)) ** 2
        d2 = ((xx - cw * 0.14) / (cw * 0.24)) ** 2 + ((yy - ch * 0.48) / (ch * 0.58)) ** 2
        glow = np.clip(np.exp(-d1 * 1.4) * 0.28 + np.exp(-d2 * 1.5) * 0.18, 0.0, 0.36)
        grad = grad * (1.0 - glow[..., None]) + _hex_bgr(GOLD)[None, None, :] * glow[..., None]

    # Subtle glossy top highlight line
    hl = np.zeros((ch, cw), dtype=np.float32)
    hl[rim:rim + max(2, int(ss * 1.5)), R:cw - R] = 0.18
    grad = grad * (1.0 - hl[..., None]) + _hex_bgr(CREAM)[None, None, :] * hl[..., None]

    # Hufflepuff scarf double-stripe trim at bottom of hero card
    if scarf:
        y1, h1 = ch - rim - int(14 * ss), int(5 * ss)
        y2, h2 = ch - rim - int(6 * ss), int(2.5 * ss)
        grad[y1:y1 + h1, :] = grad[y1:y1 + h1, :] * 0.10 + _hex_bgr(GOLD) * 0.90
        grad[y2:y2 + h2, :] = grad[y2:y2 + h2, :] * 0.30 + _hex_bgr(GOLD_DEEP) * 0.70
        step = int(18 * ss)
        for x in range(0, cw, step * 2):
            grad[y1:y1 + h1, x:min(cw, x + step)] = (
                grad[y1:y1 + h1, x:min(cw, x + step)] * 0.72 + _hex_bgr("#2a2013") * 0.28
            )

    oa = outer_m.astype(np.float32) / 255.0
    ia = inner_m.astype(np.float32) / 255.0
    region = canvas[oy:oy + ch, ox:ox + cw]
    region = region * (1.0 - oa[..., None]) + _hex_bgr(rim_hex)[None, None, :] * oa[..., None]
    region = region * (1.0 - ia[..., None]) + grad * ia[..., None]
    canvas[oy:oy + ch, ox:ox + cw] = region

    if transparent_outer:
        alpha_out[oy:oy + ch, ox:ox + cw] = np.maximum(alpha_out[oy:oy + ch, ox:ox + cw], oa)
        bgra = np.dstack([canvas, alpha_out * 255.0])
        out = np.clip(bgra, 0, 255).astype(np.uint8)
    else:
        out = np.clip(canvas, 0, 255).astype(np.uint8)

    return cv2.resize(out, (int(w), int(h)), interpolation=cv2.INTER_AREA), (ox / ss, oy / ss, cw / ss, ch / ss)


def _render_pill_rgba(w, h, fill_hex, rim_hex=None, rim_px=1.2, ss=3):
    """ปุ่มแคปซูลพื้นโปร่งใส (BGRA) ไม่มีกรอบสี่เหลี่ยมซ้อนทับบนพื้นไล่เฉด"""
    W, H = int(w * ss), int(h * ss)
    R = H // 2
    rgb = np.zeros((H, W, 3), dtype=np.float32)
    outer = _rounded_mask(W, H, R).astype(np.float32) / 255.0
    if rim_hex and rim_px > 0:
        rp = max(1, round(rim_px * ss))
        inner = _rounded_mask(W, H, max(1, R - rp), pad=rp).astype(np.float32) / 255.0
        rgb = rgb * (1.0 - outer[..., None]) + _hex_bgr(rim_hex) * outer[..., None]
        rgb = rgb * (1.0 - inner[..., None]) + _hex_bgr(fill_hex) * inner[..., None]
    else:
        rgb[:] = _hex_bgr(fill_hex)
    bgra = np.dstack([rgb, outer * 255.0])
    return cv2.resize(np.clip(bgra, 0, 255).astype(np.uint8), (int(w), int(h)), interpolation=cv2.INTER_AREA)


def _render_orb_rgba(size, color_hex, glow_hex=None, inner_dot=False, border_hex=None, ss=4):
    """วงกลมโปร่งใส Anti-aliased คมกริบสำหรับหัว Toggle, Slider และ Status Dot"""
    S = int(size * ss)
    rgb = np.zeros((S, S, 3), dtype=np.float32)
    a = np.zeros((S, S), dtype=np.float32)
    cx = cy = S / 2.0
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)

    if glow_hex:
        gr = S * 0.48
        glow = np.clip(1.0 - dist / gr, 0.0, 1.0) ** 1.8 * 0.48
        rgb = rgb * (1.0 - glow[..., None]) + _hex_bgr(glow_hex) * glow[..., None]
        a = np.maximum(a, glow)
        core_r = S * 0.30
    else:
        core_r = S * 0.46

    if border_hex:
        bm = np.clip(core_r + 1.0 - dist, 0.0, 1.0)
        rgb = rgb * (1.0 - bm[..., None]) + _hex_bgr(border_hex) * bm[..., None]
        a = np.maximum(a, bm)
        fill_r = core_r - max(1.2, 1.3 * ss)
    else:
        fill_r = core_r

    fm = np.clip(fill_r + 0.8 - dist, 0.0, 1.0)
    rgb = rgb * (1.0 - fm[..., None]) + _hex_bgr(color_hex) * fm[..., None]
    a = np.maximum(a, fm)

    if inner_dot:
        dm = np.clip(fill_r * 0.38 + 0.8 - dist, 0.0, 1.0)
        rgb = rgb * (1.0 - dm[..., None]) + _hex_bgr("#fffbe8") * dm[..., None]

    bgra = np.dstack([rgb, a * 255.0])
    return _to_photo(cv2.resize(np.clip(bgra, 0, 255).astype(np.uint8), (int(size), int(size)), interpolation=cv2.INTER_AREA))


def _render_halo_ring_rgba(size, color_hex, thickness=1.8, glow_alpha=0.35, ss=3):
    """วงแหวนเรืองแสง Anti-aliased คมเนียนสำหรับตราบ้านและน้องแบดเจอร์"""
    S = int(size * ss)
    rgb = np.zeros((S, S, 3), dtype=np.float32)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    c = (S - 1) / 2.0
    dist = np.sqrt((xx - c) ** 2 + (yy - c) ** 2)
    ring_r = S * 0.42
    half_t = max(0.8, thickness * ss * 0.5)
    ring_a = np.clip(1.0 - np.abs(dist - ring_r) / half_t, 0.0, 1.0)
    glow_a = np.exp(-((dist - ring_r) / (S * 0.055)) ** 2) * glow_alpha
    a = np.clip(np.maximum(ring_a * 0.92, glow_a), 0.0, 1.0)
    rgb[:] = _hex_bgr(color_hex)[None, None, :]
    bgra = np.dstack([rgb, a * 255.0])
    return _to_photo(cv2.resize(np.clip(bgra, 0, 255).astype(np.uint8), (int(size), int(size)), interpolation=cv2.INTER_AREA))


def _render_feature_badge(kind, size, ss=3):
    """สร้างไอคอนมินิมอลน่ารักในวงกลมสีทอง (BGRA โปร่งใส)"""
    S = int(size * ss)
    rgb = np.zeros((S, S, 3), dtype=np.float32)
    mask = np.zeros((S, S), dtype=np.uint8)
    cx, cy = S // 2, S // 2
    r_out = int(S * 0.46)
    cv2.circle(mask, (cx, cy), r_out, 255, -1, cv2.LINE_AA)
    cv2.circle(rgb, (cx, cy), r_out, _hex_bgr(GOLD_DEEP).tolist(), -1, cv2.LINE_AA)
    cv2.circle(rgb, (cx, cy), r_out - int(1.9 * ss), _hex_bgr("#2c2214").tolist(), -1, cv2.LINE_AA)

    gold = _hex_bgr(GOLD).tolist()
    cream = _hex_bgr(CREAM).tolist()
    if kind == "fish":
        body_c = (int(cx - 2 * ss), int(cy - 1 * ss))
        cv2.ellipse(rgb, body_c, (int(9 * ss), int(5.5 * ss)), 0, 0, 360, gold, -1, cv2.LINE_AA)
        tail = np.array([
            [cx + int(5 * ss), cy - int(1 * ss)],
            [cx + int(12 * ss), cy - int(6.5 * ss)],
            [cx + int(12 * ss), cy + int(4.5 * ss)],
        ], np.int32)
        cv2.fillPoly(rgb, [tail], gold, cv2.LINE_AA)
        cv2.circle(rgb, (cx - int(6 * ss), cy - int(2 * ss)), max(2, int(1.5 * ss)), _hex_bgr("#1c160e").tolist(), -1, cv2.LINE_AA)
        cv2.circle(rgb, (cx - int(6.3 * ss), cy - int(2.3 * ss)), max(1, int(0.6 * ss)), cream, -1, cv2.LINE_AA)
        cv2.ellipse(rgb, (cx, cy + int(8.5 * ss)), (int(8 * ss), int(2 * ss)), 0, 10, 170, _hex_bgr(GOLD_SOFT).tolist(), max(1, int(1.2 * ss)), cv2.LINE_AA)
    elif kind == "goblin":                       # ไม้กายสิทธิ์กับประกาย
        cv2.line(rgb, (cx - int(9 * ss), cy + int(9 * ss)), (cx + int(5 * ss), cy - int(5 * ss)), gold, int(2.6 * ss), cv2.LINE_AA)
        for dx, dy, r in ((8, -9, 2.6), (10, 1, 1.5), (-2, -10, 1.5)):
            cv2.circle(rgb, (cx + int(dx * ss), cy + int(dy * ss)), int(r * ss), cream, -1, cv2.LINE_AA)
    else:
        stem_pts = np.array([[cx, cy + int(11 * ss)], [cx, cy - int(2 * ss)]], np.int32)
        cv2.polylines(rgb, [stem_pts], False, gold, max(2, int(2.2 * ss)), cv2.LINE_AA)
        cv2.ellipse(rgb, (cx - int(6 * ss), cy - int(1 * ss)), (int(6.5 * ss), int(3.8 * ss)), 32, 0, 360, gold, -1, cv2.LINE_AA)
        cv2.ellipse(rgb, (cx + int(6 * ss), cy - int(2.5 * ss)), (int(6.5 * ss), int(3.8 * ss)), -32, 0, 360, _hex_bgr(GOLD_SOFT).tolist(), -1, cv2.LINE_AA)
        cv2.circle(rgb, (cx, cy - int(9 * ss)), max(2, int(2.2 * ss)), cream, -1, cv2.LINE_AA)

    bgra = np.dstack([rgb, mask.astype(np.float32)])
    return _to_photo(cv2.resize(np.clip(bgra, 0, 255).astype(np.uint8), (int(size), int(size)), interpolation=cv2.INTER_AREA))


def _remove_outer_bg_alpha(src_bgr, lo=20.0, hi=54.0):
    """ลบพื้นหลังสีเข้มรอบนอกแบบ Floodfill แล้วคืน alpha mask เนียน ๆ (เก็บตา/ผ้าพันคอ/โล่ไว้ครบ)"""
    h, w = src_bgr.shape[:2]
    samples = np.concatenate([
        src_bgr[:10, :10].reshape(-1, 3), src_bgr[:10, -10:].reshape(-1, 3),
        src_bgr[-10:, :10].reshape(-1, 3), src_bgr[-10:, -10:].reshape(-1, 3),
    ], axis=0)
    bg = np.median(samples, axis=0)
    diff = np.linalg.norm(src_bgr.astype(np.float32) - bg.astype(np.float32), axis=2)
    outer = (diff < hi).astype(np.uint8) * 255
    flood = outer.copy()
    mask = np.zeros((h + 2, w + 2), np.uint8)
    for px, py in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        if flood[py, px] == 255:
            cv2.floodFill(flood, mask, (px, px * 0 + py), 128)
    is_bg = flood == 128
    alpha = np.ones((h, w), dtype=np.float32)
    alpha[is_bg] = np.clip((diff[is_bg] - lo) / max(1.0, hi - lo), 0.0, 1.0)
    return cv2.GaussianBlur(alpha, (3, 3), 0.8)


def _prepare_mascot_frames(size, count=20):
    """สร้างเฟรมแอนิเมชันน้องแบดเจอร์พื้นโปร่งใส (BGRA) หายใจเบา ๆ + แสงต้นไม้เรืองรอง"""
    src = _decode_b64_bgr(MASCOT_B64)
    h, w = src.shape[:2]
    # Keep soft warm golden glow around badger, fade outer dark edge cleanly to transparent
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.sqrt(((xx - w / 2) / (w * 0.48)) ** 2 + ((yy - h / 2) / (h * 0.48)) ** 2)
    radial = np.clip((1.0 - dist) / 0.30, 0.0, 1.0)
    # Luminance-assisted transparency removes dark box corners smoothly
    outer_bg = _remove_outer_bg_alpha(src, lo=16.0, hi=68.0)
    alpha_base = np.maximum(outer_bg * radial, np.clip(outer_bg - 0.15, 0.0, 1.0) * radial)
    alpha_base = cv2.GaussianBlur(alpha_base, (3, 3), 0.8)

    # Center of the glowing golden sprout held by the badger
    sp_dist = ((xx - w * 0.47) / (w * 0.16)) ** 2 + ((yy - h * 0.56) / (h * 0.16)) ** 2
    sprout_glow = np.exp(-sp_dist * 1.4)

    frames = []
    out_s = int(size)
    for i in range(count):
        phase = 2.0 * math.pi * i / count
        sx = 1.0 - 0.014 * math.sin(phase)
        sy = 1.0 + 0.026 * math.sin(phase)
        glow_amp = 0.08 + 0.16 * (0.5 + 0.5 * math.sin(phase * 2.0))

        img_f = np.clip(
            src.astype(np.float32) + _hex_bgr(GOLD_SOFT)[None, None, :] * (sprout_glow[..., None] * glow_amp),
            0, 255,
        )
        rgba = np.dstack([img_f, alpha_base * 255.0])

        nw = max(16, round(out_s * sx))
        nh = max(16, round(out_s * sy))
        scaled = cv2.resize(rgba, (nw, nh), interpolation=cv2.INTER_AREA)

        canvas = np.zeros((out_s + 10, out_s + 10, 4), dtype=np.float32)
        ox = (canvas.shape[1] - nw) // 2
        oy = canvas.shape[0] - nh - 2
        y0, x0 = max(0, oy), max(0, ox)
        y1, x1 = min(canvas.shape[0], oy + nh), min(canvas.shape[1], ox + nw)
        canvas[y0:y1, x0:x1] = scaled[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
        frames.append(_to_photo(np.clip(canvas, 0, 255).astype(np.uint8)))
    return frames


def _prepare_crest_frames(size, count=24):
    """สร้างเฟรมแอนิเมชันตราสัญลักษณ์บ้านพื้นโปร่งใส (BGRA) โยกเบา ๆ + แสงทองวิบวับพาดผ่าน"""
    src = _decode_b64_bgr(CREST_B64)
    alpha = _remove_outer_bg_alpha(src, lo=20.0, hi=54.0)

    base_s = int(size)
    src_rgba = np.dstack([src.astype(np.float32), alpha * 255.0])
    resized = cv2.resize(src_rgba, (base_s, base_s), interpolation=cv2.INTER_AREA)

    pad = max(12, base_s // 6)
    fs = base_s + pad * 2
    yy, xx = np.mgrid[0:fs, 0:fs].astype(np.float32)
    diag = (xx + yy) / (2.0 * fs)

    frames = []
    for i in range(count):
        phase = 2.0 * math.pi * i / count
        angle = 4.5 * math.sin(phase)
        scale = 1.0 + 0.025 * math.sin(phase * 2.0)

        M = cv2.getRotationMatrix2D((base_s / 2.0, base_s / 2.0), angle, scale)
        M[0, 2] += pad
        M[1, 2] += pad
        warped = cv2.warpAffine(
            resized, M, (fs, fs),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=(0, 0, 0, 0),
        )

        # Diagonal gold shimmer sweep across the shield
        pos = (i / count) * 1.9 - 0.35
        shimmer = np.exp(-((diag - pos) / 0.085) ** 2) * 0.32
        a = warped[..., 3:4] / 255.0
        rgb = np.clip(warped[..., :3] + _hex_bgr(CREAM)[None, None, :] * shimmer[..., None] * a, 0, 255)
        bgra = np.dstack([rgb, warped[..., 3]])
        frames.append(_to_photo(np.clip(bgra, 0, 255).astype(np.uint8)))
    return frames


def _build_window_icon():
    """ใช้ตราสัญลักษณ์บ้านเป็นไอคอนหน้าต่างแทนรูปขนนกของ Tk"""
    src = _decode_b64_bgr(CREST_B64)
    alpha = _remove_outer_bg_alpha(src, lo=20.0, hi=54.0)
    bgra = np.dstack([src.astype(np.float32), alpha * 255.0])
    return _to_photo(cv2.resize(np.clip(bgra, 0, 255).astype(np.uint8), (64, 64), interpolation=cv2.INTER_AREA))


def _apply_dwm_style(root):
    """เปิดขอบหน้าต่างโค้งมนและแถบหัวมืดบน Windows 11"""
    try:
        hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
        if not hwnd:
            hwnd = root.winfo_id()
        dwmapi = ctypes.windll.dwmapi
        val_dark = ctypes.c_int(1)
        dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(val_dark), ctypes.sizeof(val_dark))
        val_round = ctypes.c_int(2)
        dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(val_round), ctypes.sizeof(val_round))
        val_cap = ctypes.c_int(0x000B1014)
        dwmapi.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(val_cap), ctypes.sizeof(val_cap))
        val_txt = ctypes.c_int(0x0044C1F2)
        dwmapi.DwmSetWindowAttribute(hwnd, 36, ctypes.byref(val_txt), ctypes.sizeof(val_txt))
    except Exception:
        pass


class RoundedPillButton(tk.Canvas):
    """ปุ่มแคปซูลขอบมนพื้นโปร่งใสพร้อม hover glow และ click feedback"""

    def __init__(self, parent, text, command, w, h, s, primary=True, bg=BG_DARK, font_px=13):
        super().__init__(parent, width=w, height=h, bg=bg, bd=0, highlightthickness=0, cursor="hand2")
        self.command = command
        if primary:
            self._img_idle = _to_photo(_render_pill_rgba(w, h, GOLD, GOLD_SOFT, rim_px=1.1))
            self._img_hover = _to_photo(_render_pill_rgba(w, h, GOLD_SOFT, CREAM, rim_px=1.3))
            fg = "#1a140c"
        else:
            self._img_idle = _to_photo(_render_pill_rgba(w, h, "#241c12", GOLD_DEEP, rim_px=1.3))
            self._img_hover = _to_photo(_render_pill_rgba(w, h, "#322718", GOLD, rim_px=1.5))
            fg = CREAM

        self._bg_item = self.create_image(0, 0, anchor="nw", image=self._img_idle)
        self._txt_item = self.create_text(
            w / 2, h / 2, text=text, fill=fg,
            font=(FONT_THAI, -round(font_px * s), "bold"),
        )
        self.bind("<Enter>", lambda _e: self.itemconfig(self._bg_item, image=self._img_hover))
        self.bind("<Leave>", lambda _e: self.itemconfig(self._bg_item, image=self._img_idle))
        self.bind("<Button-1>", self._on_click)

    def _on_click(self, _e):
        self.move(self._txt_item, 0, 1)
        self.after(90, lambda: self.winfo_exists() and self.move(self._txt_item, 0, -1))
        if self.command:
            self.command()


class TogglePill:
    """สวิตช์เปิด-ปิดแคปซูล Anti-aliased พร้อมลูกกลมเลื่อนแบบนุ่มนวล"""

    def __init__(self, canvas, x, y, w, h, s, on_toggle, photos_keep):
        self.c, self.x, self.y, self.w, self.h, self.s = canvas, x, y, w, h, s
        self.on_toggle = on_toggle
        self.state = False
        self.pos = 0.0
        self._last_bucket = -1

        # Pre-render smooth anti-aliased track & knob states
        self.track_frames = []
        steps = 8
        for i in range(steps + 1):
            t = i / steps
            fill = _lerp_hex("#16110c", GOLD, t)
            rim = _lerp_hex(GOLD_DEEP, CREAM, t)
            self.track_frames.append(_to_photo(_render_pill_rgba(w, h, fill, rim, rim_px=1.4)))
        photos_keep.extend(self.track_frames)

        knob_sz = round(h - 7 * s)
        self.knob_off = _render_orb_rgba(knob_sz, GOLD_SOFT, border_hex="#2d2315")
        self.knob_on = _render_orb_rgba(knob_sz, "#1c150c", border_hex="#3a2d16")
        photos_keep.extend((self.knob_off, self.knob_on))

        self.knob_x0 = x + 3.5 * s + knob_sz / 2.0
        self.knob_x1 = x + w - 3.5 * s - knob_sz / 2.0
        ky = y + h / 2.0

        self.track_item = canvas.create_image(x, y, anchor="nw", image=self.track_frames[0])
        self.knob_item = canvas.create_image(self.knob_x0, ky, image=self.knob_off)
        self.label = canvas.create_text(
            x + w * 0.64, ky, text="เริ่ม", fill=CREAM,
            font=(FONT_THAI, -round(11.5 * s), "bold"),
        )
        self.hit = canvas.create_rectangle(x - 4 * s, y - 4 * s, x + w + 4 * s, y + h + 4 * s, fill="", outline="")
        canvas.tag_bind(self.hit, "<Button-1>", lambda _e: self.on_toggle())
        canvas.tag_bind(self.hit, "<Enter>", lambda _e: canvas.config(cursor="hand2"))
        canvas.tag_bind(self.hit, "<Leave>", lambda _e: canvas.config(cursor=""))

    def set_state(self, on):
        self.state = bool(on)

    def step(self):
        target = 1.0 if self.state else 0.0
        if abs(self.pos - target) < 0.01:
            self.pos = target
        else:
            self.pos += (target - self.pos) * 0.28

        t = self.pos
        bucket = round(t * (len(self.track_frames) - 1))
        if bucket != self._last_bucket:
            self._last_bucket = bucket
            self.c.itemconfig(self.track_item, image=self.track_frames[bucket])

        kx = self.knob_x0 + (self.knob_x1 - self.knob_x0) * t
        ky = self.y + self.h / 2.0
        self.c.coords(self.knob_item, kx, ky)
        if t > 0.5:
            self.c.itemconfig(self.knob_item, image=self.knob_on)
            self.c.coords(self.label, self.x + self.w * 0.36, ky)
            self.c.itemconfig(self.label, text="หยุด", fill="#1b140b")
        else:
            self.c.itemconfig(self.knob_item, image=self.knob_off)
            self.c.coords(self.label, self.x + self.w * 0.64, ky)
            self.c.itemconfig(self.label, text="เริ่ม", fill=CREAM)


class SmoothSlider:
    """แถบเลื่อนขอบมนสีทองแบบทันสมัย ลากหรือคลิกปรับค่าได้ลื่นไหล"""

    def __init__(self, canvas, x, y, w, s, low, high, step, value, fmt, on_change, photos_keep):
        self.c, self.x, self.y, self.w, self.s = canvas, x, y, w, s
        self.low, self.high, self.step, self.fmt, self.on_change = low, high, step, fmt, on_change
        self.th = round(7 * s)
        self.knob_sz = round(26 * s)
        self.value = float(value)

        cy = y + round(10 * s)
        self.track_border = canvas.create_line(x, cy, x + w, cy, fill="#3c2f1a", width=self.th + 2, capstyle="round")
        self.track_bg = canvas.create_line(x, cy, x + w, cy, fill=CARD_RECESS, width=self.th, capstyle="round")
        self.track_fill = canvas.create_line(x, cy, x + 2, cy, fill=GOLD, width=self.th, capstyle="round")

        self.knob_img = _render_orb_rgba(self.knob_sz, GOLD_SOFT, glow_hex=GOLD, inner_dot=True, border_hex="#1c150c")
        photos_keep.append(self.knob_img)
        self.knob_item = canvas.create_image(x, cy, image=self.knob_img)

        self.val_text = canvas.create_text(
            x + w + round(15 * s), cy, anchor="w", text=self.fmt(self.value),
            fill=GOLD_SOFT, font=(FONT_THAI, -round(11 * s), "bold"),
        )

        self.hit = canvas.create_rectangle(x - 10 * s, cy - 14 * s, x + w + 10 * s, cy + 14 * s, fill="", outline="")
        canvas.tag_bind(self.hit, "<Button-1>", self._drag)
        canvas.tag_bind(self.hit, "<B1-Motion>", self._drag)
        canvas.tag_bind(self.hit, "<Enter>", lambda _e: canvas.config(cursor="hand2"))
        canvas.tag_bind(self.hit, "<Leave>", lambda _e: canvas.config(cursor=""))
        self._redraw()

    def _drag(self, event):
        frac = max(0.0, min(1.0, (event.x - self.x) / max(1.0, self.w)))
        raw = self.low + frac * (self.high - self.low)
        snapped = round(round((raw - self.low) / self.step) * self.step + self.low, 6)
        snapped = max(self.low, min(self.high, snapped))
        if abs(snapped - self.value) > 1e-9:
            self.value = snapped
            self._redraw()
            self.on_change(snapped)

    def _redraw(self):
        frac = (self.value - self.low) / max(1e-9, (self.high - self.low))
        kx = self.x + frac * self.w
        cy = self.y + round(10 * self.s)
        self.c.coords(self.track_fill, self.x, cy, max(self.x + 1, kx), cy)
        self.c.coords(self.knob_item, kx, cy)
        self.c.itemconfig(self.val_text, text=self.fmt(self.value))


class App:
    def __init__(self, root):
        self.root, self.q = root, queue.Queue()
        self.on = {"fish": False, "herb": False, "goblin": False}
        self.count = {"fish": 0, "herb": 0, "goblin": 0}
        self.paused, self.alive = False, True
        self.toggles, self.sliders, self.card_refs = {}, {}, {}
        self.anim_tick = 0
        self._photos = []

        try:
            self.s = max(1.0, min(1.85, root.winfo_fpixels("1i") / 96.0))
        except Exception:
            self.s = 1.0
        # ย่อให้พอดีจอ เพราะมีการ์ด 3 ใบ
        self.s = max(0.8, min(self.s, (root.winfo_screenheight() - 90) / 850))
        s = self.s

        ver = cloud.local_version()
        root.title(f"SOISOI Helper v{ver} - พัฒนาโดย SOISOI")
        root.configure(bg=BG_DARK)
        root.resizable(False, False)

        try:
            self._win_icon = _build_window_icon()
            root.iconphoto(True, self._win_icon)
        except Exception:
            pass

        W = round(484 * s)
        self.W = W

        main = tk.Frame(root, bg=BG_DARK)
        main.pack(fill="both", expand=True)

        # ---------- 1. Hero Header (ขอบมน + ตราบ้านขยับได้ + น้องแบดเจอร์ขยับได้ + ละอองทอง) ----------
        hero_w, hero_h = W - round(24 * s), round(180 * s)
        self.hero = tk.Canvas(main, width=hero_w, height=hero_h, bg=BG_DARK, bd=0, highlightthickness=0)
        self.hero.pack(pady=(round(10 * s), round(4 * s)))

        hero_img_arr, hero_box = _render_rounded_card(
            hero_w, hero_h, round(24 * s), HERO_TOP, HERO_BOT, GOLD_DEEP,
            outer_hex=BG_DARK, rim_px=1.6, shadow_px=6, scarf=True, top_glow=True,
        )
        hero_photo = _to_photo(hero_img_arr)
        self._photos.append(hero_photo)
        self.hero.create_image(0, 0, anchor="nw", image=hero_photo)

        hx, hy, hw, hh_ = hero_box

        # Drifting golden fireflies kept in the warm side aura zones (never covering center title text!)
        rng = random.Random(42)
        self.particles = []
        self._hero_hx, self._hero_hy, self._hero_hw, self._hero_hh = hx, hy, hw, hh_
        for idx in range(16):
            if idx % 2 == 0:
                px = hx + rng.uniform(16 * s, round(122 * s))
            else:
                px = hx + rng.uniform(hw - round(136 * s), hw - 16 * s)
            py = hy + rng.uniform(16 * s, hh_ - 26 * s)
            pr = rng.uniform(1.0 * s, 2.2 * s)
            spd = rng.uniform(0.16 * s, 0.38 * s)
            ph = rng.uniform(0, math.tau)
            col = rng.choice((GOLD, GOLD_SOFT, CREAM))
            item = self.hero.create_oval(px - pr, py - pr, px + pr, py + pr, fill=col, outline="")
            self.particles.append([item, px, py, pr, spd, ph, idx % 2])

        # Transparent animated crest (left) & mascot (right)
        crest_base_sz = round(76 * s)
        mascot_base_sz = round(112 * s)
        self.crest_frames = _prepare_crest_frames(crest_base_sz, count=24)
        self.mascot_frames = _prepare_mascot_frames(mascot_base_sz, count=20)
        self._photos.extend(self.crest_frames)
        self._photos.extend(self.mascot_frames)

        self.crest_cx, self.crest_cy = hx + round(58 * s), hy + round(76 * s)
        self.mascot_cx, self.mascot_cy = hx + hw - round(66 * s), hy + round(76 * s)

        # Smooth anti-aliased pulsing halo rings (pre-rendered RGBA frames)
        self.crest_halo_frames = [
            _render_halo_ring_rgba(round((98 + i * 2.0) * s), _lerp_hex("#5a441d", GOLD, i / 7.0),
                                   thickness=1.6, glow_alpha=0.14 + 0.24 * (i / 7.0))
            for i in range(8)
        ]
        self.mascot_halo_frames = [
            _render_halo_ring_rgba(round((116 + i * 2.2) * s), _lerp_hex("#5c461e", GOLD_SOFT, i / 7.0),
                                   thickness=1.7, glow_alpha=0.16 + 0.24 * (i / 7.0))
            for i in range(8)
        ]
        self._photos.extend(self.crest_halo_frames)
        self._photos.extend(self.mascot_halo_frames)

        self.crest_halo = self.hero.create_image(self.crest_cx, self.crest_cy, image=self.crest_halo_frames[0])
        self.mascot_halo = self.hero.create_image(self.mascot_cx, self.mascot_cy, image=self.mascot_halo_frames[0])

        self.crest_item = self.hero.create_image(self.crest_cx, self.crest_cy, image=self.crest_frames[0])
        self.mascot_item = self.hero.create_image(self.mascot_cx, self.mascot_cy, image=self.mascot_frames[0])

        # Cute twinkling 4-point stars orbiting delicately around outer edges
        self.stars = []
        for cx, cy, rx, ry, phase, col in (
            (self.mascot_cx, self.mascot_cy, round(54 * s), round(48 * s), 0.2, CREAM),
            (self.mascot_cx, self.mascot_cy, round(56 * s), round(46 * s), 3.3, GOLD_SOFT),
            (self.crest_cx, self.crest_cy, round(46 * s), round(42 * s), 1.4, GOLD_SOFT),
            (self.crest_cx, self.crest_cy, round(46 * s), round(42 * s), 4.6, CREAM),
        ):
            st = self.hero.create_polygon([0, 0, 0, 0, 0, 0, 0, 0], fill=col, outline="")
            self.stars.append((st, cx, cy, rx, ry, phase))

        # Luxurious centered typography
        tx = hx + hw * 0.48
        self.hero.create_text(tx + 1, hy + round(36 * s) + 2, text="SOISOI", fill="#0c0905",
                              font=(FONT_DISPLAY, -round(31 * s), "bold"))
        self.hero.create_text(tx, hy + round(36 * s), text="SOISOI", fill=GOLD_SOFT,
                              font=(FONT_DISPLAY, -round(31 * s), "bold"))
        self.hero.create_text(tx, hy + round(65 * s), text="Helper", fill=CREAM,
                              font=(FONT_DISPLAY, -round(17 * s), "bold italic"))

        # Transparent house emblem pill badge (zero square border!)
        bp_w, bp_h = round(160 * s), round(24 * s)
        bp_photo = _to_photo(_render_pill_rgba(bp_w, bp_h, "#221a0f", GOLD_DEEP, rim_px=1.2))
        self._photos.append(bp_photo)
        self.hero.create_image(tx, hy + round(96 * s), image=bp_photo)
        self.hero.create_text(tx, hy + round(96 * s), text="ฮัฟเฟิลพัฟ  •  Hufflepuff", fill=GOLD,
                              font=(FONT_THAI, -round(10.5 * s), "bold"))

        self.hero.create_text(tx, hy + round(126 * s), text=f"v{ver}   •   พัฒนาโดย SOISOI",
                              fill=TEXT_MUTED, font=(FONT_THAI, -round(10.5 * s)))

        # ---------- 2. Feature Cards ----------
        self._make_card(
            main, "fish", "ตกปลาอัตโนมัติ", "กด F ตอนเข็มสีขาวอยู่ในแถบเขียว",
            "เว้นขอบแถบเขียว", fb, "MARGIN", 0.05, 0.40, 0.01,
            lambda v: f"{v:.2f}",
        )
        self._make_card(
            main, "herb", "ตัวช่วยเก็บสมุนไพร", "เดินหาต้นเอง แล้วโปรแกรมกด F และ Space ให้",
            "กด Space ล่วงหน้า", hh, "LEAD", 0.0, 0.12, 0.005,
            lambda v: f"{v:.3f} วิ",
        )

        self._make_card(
            main, "goblin", "ตีก็อบลินอัตโนมัติ", "กด F4 ยืนชิล แล้วร่ายคาถาเมื่อมีก็อบลิน",
            "ร่ายคาถาทุก", gob, "CAST_EVERY", 0.4, 2.0, 0.1,
            lambda v: f"{v:.1f} วิ",
        )

        # ---------- 3. Status & Activity Log Card ----------
        log_w, log_h = W - round(24 * s), round(178 * s)
        log_canvas = tk.Canvas(main, width=log_w, height=log_h, bg=BG_DARK, bd=0, highlightthickness=0)
        log_canvas.pack(pady=(round(4 * s), round(4 * s)))
        lc_arr, lc_box = _render_rounded_card(
            log_w, log_h, round(20 * s), CARD_IDLE, "#1b150e", GOLD_RIM_IDLE,
            outer_hex=BG_DARK, rim_px=1.3, shadow_px=5,
        )
        lc_photo = _to_photo(lc_arr)
        self._photos.append(lc_photo)
        log_canvas.create_image(0, 0, anchor="nw", image=lc_photo)

        lx, ly, lw, lh = lc_box
        self.log_canvas = log_canvas

        # Crisp anti-aliased pulsing status orbs
        dot_x, dot_y = lx + round(23 * s), ly + round(23 * s)
        orb_sz = round(24 * s)
        self._status_orbs = {
            "gold": _render_orb_rgba(orb_sz, GOLD, glow_hex=GOLD),
            "emerald": _render_orb_rgba(orb_sz, EMERALD, glow_hex=EMERALD),
            "amber": _render_orb_rgba(orb_sz, AMBER, glow_hex=AMBER),
        }
        self._photos.extend(self._status_orbs.values())
        self.status_orb_item = log_canvas.create_image(dot_x, dot_y, image=self._status_orbs["gold"])
        self.status_key = "gold"
        self.dot_cx, self.dot_cy = dot_x, dot_y

        self.status_text_item = log_canvas.create_text(
            lx + round(38 * s), dot_y, anchor="w",
            text="กดเริ่ม แล้วสลับเข้าเกม", fill=CREAM,
            font=(FONT_THAI, -round(12.5 * s), "bold"),
        )

        # Transparent-outer recessed rounded log box
        bx, by = lx + round(14 * s), ly + round(40 * s)
        bw, bh = lw - round(28 * s), lh - round(74 * s)
        recess_arr, _ = _render_rounded_card(
            bw, bh, round(12 * s), CARD_RECESS, CARD_RECESS, "#382c18",
            rim_px=1.1, shadow_px=0, transparent_outer=True,
        )
        recess_photo = _to_photo(recess_arr)
        self._photos.append(recess_photo)
        log_canvas.create_image(bx, by, anchor="nw", image=recess_photo)

        self.log = tk.Listbox(
            log_canvas, bg=CARD_RECESS, fg=TEXT_MUTED,
            selectbackground="#3a2c16", selectforeground=GOLD_SOFT,
            bd=0, highlightthickness=0, activestyle="none",
            font=(FONT_THAI, -round(10.5 * s)),
        )
        log_canvas.create_window(
            bx + round(10 * s), by + round(7 * s), anchor="nw",
            width=bw - round(20 * s), height=bh - round(14 * s), window=self.log,
        )

        # Transparent hotkey pill badges
        hy_keys = ly + lh - round(18 * s)
        specs = [("F8", "พัก/ทำต่อ"), ("F9", "บันทึกภาพ"), ("F10", "ปิดโปรแกรม")]
        col_w = (lw - round(28 * s)) / 3
        for idx, (k, desc) in enumerate(specs):
            kx = lx + round(14 * s) + col_w * idx + col_w * 0.5
            kw, kh = round(34 * s), round(18 * s)
            kp = _to_photo(_render_pill_rgba(kw, kh, "#2d2315", GOLD_DEEP, rim_px=1.0))
            self._photos.append(kp)
            log_canvas.create_image(kx - round(32 * s), hy_keys, image=kp)
            log_canvas.create_text(kx - round(32 * s), hy_keys, text=k, fill=GOLD_SOFT,
                                   font=(FONT_THAI, -round(9.5 * s), "bold"))
            log_canvas.create_text(kx - round(11 * s), hy_keys, anchor="w", text=desc,
                                   fill=TEXT_DIM, font=(FONT_THAI, -round(10 * s)))

        # ---------- 4. Footer Rounded Pill Buttons ----------
        foot = tk.Frame(main, bg=BG_DARK)
        foot.pack(pady=(round(4 * s), round(12 * s)))
        RoundedPillButton(foot, "✦  ตรวจอัปเดต", self.check_update, round(156 * s), round(38 * s), s, primary=True).pack(side="left", padx=round(6 * s))
        RoundedPillButton(foot, "☁  ตั้งลิงก์คลาวด์", self.set_cloud, round(168 * s), round(38 * s), s, primary=False).pack(side="left", padx=round(6 * s))

        # Apply Windows 11 dark title bar & rounded window corners after layout
        root.update_idletasks()
        _apply_dwm_style(root)

        self.add_log("ยินดีต้อนรับสู่ SOISOI Helper ธีมฮัฟเฟิลพัฟ")

        if cloud.base_url():
            self.check_update()

        root.protocol("WM_DELETE_WINDOW", self.close)
        threading.Thread(target=self.worker, daemon=True).start()
        self.poll()
        self.animate()

    def _make_card(self, parent, key, title, detail, slider_label, module, name, low, high, step, fmt):
        s = self.s
        cw, ch = self.W - round(24 * s), round(130 * s)
        cv = tk.Canvas(parent, width=cw, height=ch, bg=BG_DARK, bd=0, highlightthickness=0)
        cv.pack(pady=round(3 * s))

        idle_arr, box = _render_rounded_card(
            cw, ch, round(20 * s), CARD_IDLE, "#1a140d", GOLD_RIM_IDLE,
            outer_hex=BG_DARK, rim_px=1.3, shadow_px=5,
        )
        act_arr, _ = _render_rounded_card(
            cw, ch, round(20 * s), CARD_ACTIVE, "#1f180e", GOLD,
            outer_hex=BG_DARK, rim_px=1.9, shadow_px=5,
        )
        img_idle = _to_photo(idle_arr)
        img_act = _to_photo(act_arr)
        self._photos.extend((img_idle, img_act))
        bg_item = cv.create_image(0, 0, anchor="nw", image=img_idle)

        bx, by, bw, bh = box
        badge = _render_feature_badge(key, round(40 * s))
        self._photos.append(badge)
        cv.create_image(bx + round(34 * s), by + round(31 * s), image=badge)

        cv.create_text(bx + round(62 * s), by + round(23 * s), anchor="w", text=title,
                       fill=GOLD_SOFT, font=(FONT_THAI, -round(14.5 * s), "bold"))
        cv.create_text(bx + round(62 * s), by + round(43 * s), anchor="w", text=detail,
                       fill=TEXT_MUTED, font=(FONT_THAI, -round(10 * s)))

        tw, th = round(76 * s), round(30 * s)
        toggle = TogglePill(
            cv, bx + bw - tw - round(16 * s), by + round(16 * s), tw, th, s,
            on_toggle=lambda k=key: self.toggle(k), photos_keep=self._photos,
        )
        self.toggles[key] = toggle

        cv.create_text(bx + round(16 * s), by + round(71 * s), anchor="w", text=slider_label,
                       fill=TEXT_DIM, font=(FONT_THAI, -round(10 * s)))
        slider = SmoothSlider(
            cv, bx + round(124 * s), by + round(61 * s), bw - round(206 * s), s,
            low, high, step, getattr(module, name), fmt,
            on_change=lambda v, m=module, n=name: setattr(m, n, float(v)),
            photos_keep=self._photos,
        )
        self.sliders[key] = slider

        cnt_w, cnt_h = round(126 * s), round(22 * s)
        cnt_bg = _to_photo(_render_pill_rgba(cnt_w, cnt_h, "#18130d", "#3c2f1a", rim_px=1.0))
        self._photos.append(cnt_bg)
        cv.create_image(bx + round(16 * s) + cnt_w / 2, by + bh - round(20 * s), image=cnt_bg)
        cnt_txt = cv.create_text(
            bx + round(16 * s) + cnt_w / 2, by + bh - round(20 * s),
            text="ส่งปุ่มแล้ว 0 ครั้ง", fill=TEXT_MUTED, font=(FONT_THAI, -round(10 * s)),
        )
        state_lbl = cv.create_text(
            bx + bw - round(18 * s), by + bh - round(20 * s), anchor="e",
            text="พร้อมใช้งาน", fill=TEXT_DIM, font=(FONT_THAI, -round(9.5 * s)),
        )

        self.card_refs[key] = {
            "canvas": cv, "bg": bg_item, "idle": img_idle, "active": img_act,
            "counter": cnt_txt, "state": state_lbl,
        }

    def animate(self):
        if not self.alive:
            return
        self.anim_tick += 1
        t = self.anim_tick * 0.065
        s = self.s

        # 1. Animated House Crest (sway + diagonal gold shimmer + smooth anti-aliased pulsing ring)
        ci = (self.anim_tick // 2) % len(self.crest_frames)
        cy_off = math.sin(t * 1.1) * 2.4 * s
        self.hero.coords(self.crest_item, self.crest_cx, self.crest_cy + cy_off)
        self.hero.itemconfig(self.crest_item, image=self.crest_frames[ci])

        cp = 0.5 + 0.5 * math.sin(t * 1.8)
        chi = min(len(self.crest_halo_frames) - 1, round(cp * (len(self.crest_halo_frames) - 1)))
        self.hero.coords(self.crest_halo, self.crest_cx, self.crest_cy + cy_off)
        self.hero.itemconfig(self.crest_halo, image=self.crest_halo_frames[chi])

        # 2. Animated Cute Badger Mascot (floating bob + breathing + sprout pulse)
        mi = (self.anim_tick // 2) % len(self.mascot_frames)
        my_off = math.sin(t * 1.25 + 0.7) * 3.2 * s
        self.hero.coords(self.mascot_item, self.mascot_cx, self.mascot_cy + my_off)
        self.hero.itemconfig(self.mascot_item, image=self.mascot_frames[mi])

        mp = 0.5 + 0.5 * math.sin(t * 1.8 + 1.2)
        mhi = min(len(self.mascot_halo_frames) - 1, round(mp * (len(self.mascot_halo_frames) - 1)))
        self.hero.coords(self.mascot_halo, self.mascot_cx, self.mascot_cy + my_off)
        self.hero.itemconfig(self.mascot_halo, image=self.mascot_halo_frames[mhi])

        # 3. Twinkling 4-point magic stars orbiting delicately around mascot & crest
        for st, cx, cy, rx, ry, ph in self.stars:
            ang = t * 0.55 + ph
            sx = cx + math.cos(ang) * rx
            sy = cy + math.sin(ang) * ry
            tw = 0.30 + 0.70 * (0.5 + 0.5 * math.sin(t * 3.2 + ph * 2.1))
            outer = (4.6 * tw + 1.0) * s
            inner = outer * 0.30
            pts = [
                sx, sy - outer, sx + inner, sy - inner,
                sx + outer, sy, sx + inner, sy + inner,
                sx, sy + outer, sx - inner, sy + inner,
                sx - outer, sy, sx - inner, sy - inner,
            ]
            self.hero.coords(st, *pts)

        # 4. Drifting golden fireflies inside side aura zones
        hx, hy, hw, hh_ = self._hero_hx, self._hero_hy, self._hero_hw, self._hero_hh
        for p in self.particles:
            item, px, py, pr, spd, ph, side = p
            py -= spd
            px += math.sin(t * 0.9 + ph) * 0.24 * s
            if side == 0:
                min_x, max_x = hx + 14 * s, hx + round(122 * s)
            else:
                min_x, max_x = hx + hw - round(136 * s), hx + hw - 14 * s
            if px < min_x:
                px = min_x
            elif px > max_x:
                px = max_x
            if py < hy + 14 * s:
                py = hy + hh_ - 24 * s
                px = min_x + ((px * 37.0) % max(1.0, max_x - min_x))
            p[1], p[2] = px, py
            tw = 0.65 + 0.45 * math.sin(t * 2.6 + ph)
            rr = pr * tw
            self.hero.coords(item, px - rr, py - rr, px + rr, py + rr)

        # 5. Smooth Toggle Pill slide animations
        for tg in self.toggles.values():
            tg.step()

        # 6. Subtle pulsing status orb drift
        self.log_canvas.coords(self.status_orb_item, self.dot_cx, self.dot_cy + math.sin(t * 2.2) * 0.6 * s)
        self.log_canvas.itemconfig(self.status_orb_item, image=self._status_orbs[self.status_key])

        self.root.after(33, self.animate)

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

    def toggle(self, key):
        self.on[key] = not self.on[key]
        on = self.on[key]
        self.toggles[key].set_state(on)
        ref = self.card_refs[key]
        ref["canvas"].itemconfig(ref["bg"], image=ref["active"] if on else ref["idle"])
        ref["canvas"].itemconfig(ref["state"], text="● กำลังทำงาน" if on else "พร้อมใช้งาน",
                                 fill=EMERALD if on else TEXT_DIM)

    def close(self):
        self.alive = False
        self.root.destroy()

    def add_log(self, text):
        self.log.insert(0, time.strftime("%H:%M:%S  ") + text)
        self.log.delete(30, "end")

    def poll(self):
        if not self.alive:
            return
        while not self.q.empty():
            kind, text = self.q.get()
            if kind == "update":
                if messagebox.askyesno("มีอัปเดต", f"ติดตั้งเวอร์ชัน {text['version']} ไหม"):
                    self.background(lambda info=text: self.install(info))
                continue
            if kind == "restart":
                subprocess.Popen([sys.executable, str(cloud.HERE / "soisoi_app.py")], cwd=str(cloud.HERE))
                return self.close()
            if kind == "quit":
                return self.close()
            if kind == "status":
                self.log_canvas.itemconfig(self.status_text_item, text=text)
                if "พักอยู่" in text or "ย่ออยู่" in text or "ข้อผิดพลาด" in text:
                    self.status_key = "amber"
                elif "กำลังทำงาน" in text or "เบื้องหลัง" in text:
                    self.status_key = "emerald"
                else:
                    self.status_key = "gold"
                continue
            if kind in self.count:
                self.count[kind] += 1
                ref = self.card_refs[kind]
                ref["canvas"].itemconfig(ref["counter"], text=f"ส่งปุ่มแล้ว {self.count[kind]} ครั้ง")
            if kind == "goblin_stop" and self.on["goblin"]:
                self.toggle("goblin")
            if text:
                self.add_log(text)
        self.root.after(100, self.poll)

    def worker(self):
        try:
            self.run_bots()
        except Exception as error:                       # แสดงข้อผิดพลาดใน UI
            self.q.put(("log", f"โปรแกรมหยุดทำงาน: {error}"))
            self.q.put(("status", "เกิดข้อผิดพลาด ปิดแล้วเปิดใหม่"))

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
        last_bar = last_f = 0.0
        goblin = gob.GoblinBot()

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
                       "ตกปลาเบื้องหลัง (ทดลอง)" if game and self.on["fish"] else "รอสลับเข้าหน้าต่างเกม")
                if new != status:
                    status = new
                    self.q.put(("status", new))
                if not self.on["fish"] or self.paused:
                    fisher.reset()
                if not self.on["herb"] or self.paused:
                    cutter.reset()

                if not self.on["goblin"]:
                    goblin.reset()

                if in_game and tapped(0x78):
                    shot = screen.grab({"left": x, "top": y, "width": w, "height": h})
                    path = Path(__file__).with_name("debug.png")
                    mss.tools.to_png(shot.rgb, shot.size, output=str(path))
                    self.q.put(("log", "บันทึก debug.png แล้ว"))

                if not in_game and game and self.on["fish"] and not self.paused:
                    shot = cloud.grab_window(game)
                    if shot is not None:
                        r, s = fb.bar_region(0, 0, shot.shape[1], shot.shape[0])
                        crop = shot[r["top"]:r["top"] + r["height"], r["left"]:r["left"] + r["width"]]
                        if fisher.update(fb.detect(crop, s), time.monotonic()):
                            cloud.post_key(game)
                            self.q.put(("fish", "ตกปลาเบื้องหลัง: ส่ง F"))
                    time.sleep(0.01)
                    continue

                if self.paused or not in_game or not active:
                    time.sleep(0.05)
                    continue

                if self.on["fish"]:
                    region, s = fb.bar_region(x, y, w, h)
                    if fisher.update(fb.detect(np.asarray(screen.grab(region)), s), time.monotonic()):
                        fb.press_f(user32)
                        self.q.put(("fish", "ตกปลา: กด F"))

                if self.on["herb"]:
                    s = h / 1080
                    mid = x + w / 2

                    def grab(dx, top, width, height):
                        return np.asarray(screen.grab({
                            "left": round(mid + dx * s), "top": round(y + top * s),
                            "width": round(width * s), "height": round(height * s)}))

                    bar = hh.find_bar(grab(-218, 560, 436, 20), s)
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
                                self.q.put(("herb", "สมุนไพร: กด F"))

                if self.on["goblin"]:                  # เฉพาะตอนเกมอยู่หน้าจอ
                    result = goblin.step(screen, user32, x, y, w, h)
                    if result:
                        self.q.put(result)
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
