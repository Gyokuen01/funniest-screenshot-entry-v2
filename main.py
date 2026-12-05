#!/usr/bin/env python3
"""Funniest Screenshot On Your Phone — entry v2 (make.fun, program/v1).

Draws a fake-but-plausible WhatsApp group screenshot: a resident sends a
sweet message meant for their partner into the neighbourhood RT group,
the RT head scolds them, the RT head's wife waits for the wedding invite,
and the sender gets kicked out of the group.

The joke is a "salah kirim" (wrong-chat) story told entirely through
on-screen text, so it reads as a genuine, unstaged phone screen:
status bar, group header, chat bubbles, timestamps, and a disabled
input bar because the sender is no longer a member.

Deterministic: fixed strings, fixed layout, no clock, no randomness.
Running it twice produces byte-identical PNG output.

Usage:
    python3 main.py                # writes /output/entry.png
    python3 main.py --out out.png  # writes to a custom path
"""

import argparse
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 720, 1024
OUT_DEFAULT = "/output/entry.png"

DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
DEJAVU_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

TEAL_DARK = (7, 94, 84)       # status bar
TEAL = (0, 128, 105)          # WhatsApp header
CHAT_BG = (239, 234, 226)     # chat wallpaper
BUBBLE_IN = (255, 255, 255)
BUBBLE_OUT = (217, 253, 211)
SYSTEM_BG = (252, 243, 198)
DATE_BG = (217, 232, 245)
TEXT = (17, 27, 33)
GREY = (134, 150, 160)
GREY_DARK = (84, 101, 111)
NAME_RT = (0, 128, 105)
NAME_BU_RT = (214, 119, 20)
CHECK_BLUE = (83, 189, 235)
BOTTOM_BG = (240, 242, 245)
BOTTOM_BAR = (233, 237, 239)
RED = (255, 59, 48)
WHITE = (255, 255, 255)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, s, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    words, lines, cur = s.split(" "), [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def bubble(draw, y, max_w, lines, name=None, name_color=None,
           sender_out=False, time=""):
    """Draw one chat bubble; returns its bottom y."""
    f_name = font(DEJAVU_BOLD, 21)
    f_msg = font(DEJAVU, 25)
    f_time = font(DEJAVU, 17)
    pad, lh = 14, 33
    inner_w = max_w - 2 * pad
    wrapped = []
    for ln in lines:
        wrapped += wrap(draw, ln, f_msg, inner_w)
    content_w = max(
        [draw.textlength(ln, font=f_msg) for ln in wrapped] +
        ([draw.textlength(name, font=f_name)] if name else [0])
    )
    bw = min(max_w, content_w + 2 * pad)
    name_h = 28 if name else 0
    # Time rides the last text line when room allows, else its own line.
    last_w = draw.textlength(wrapped[-1], font=f_msg) if wrapped else 0
    time_txt = time + "  \u2713\u2713" if sender_out else time
    time_w = draw.textlength(time_txt, font=f_time)
    time_inline = (bw - 2 * pad - last_w) >= time_w + 12
    text_h = lh * len(wrapped)
    time_h = 0 if time_inline else 22
    bh = pad + name_h + text_h + time_h + pad
    bx = (W - 16 - bw) if sender_out else 16
    fill = BUBBLE_OUT if sender_out else BUBBLE_IN
    draw.rounded_rectangle([bx, y, bx + bw, y + bh], radius=16, fill=fill)
    # tail
    if sender_out:
        draw.polygon([(bx + bw - 14, y + 2), (bx + bw + 2, y + 2),
                      (bx + bw - 2, y + 18)], fill=fill)
    else:
        draw.polygon([(bx + 14, y + 2), (bx - 2, y + 2),
                      (bx + 2, y + 18)], fill=fill)
    cy = y + pad
    if name:
        draw.text((bx + pad, cy), name, font=f_name, fill=name_color)
        cy += name_h
    for ln in wrapped:
        draw.text((bx + pad, cy), ln, font=f_msg, fill=TEXT)
        cy += lh
    ty = y + bh - pad - 20
    tx = bx + bw - pad - time_w
    draw.text((tx, ty), time, font=f_time, fill=GREY)
    if sender_out:
        tw = draw.textlength(time, font=f_time)
        draw.text((tx + tw + 4, ty), "\u2713\u2713", font=f_time,
                  fill=CHECK_BLUE)
    return y + bh


def pill(draw, cx, y, text, fnt, bg, fg, pad_x=18, h=34):
    w = draw.textlength(text, font=fnt) + 2 * pad_x
    draw.rounded_rectangle([cx - w / 2, y, cx + w / 2, y + h],
                           radius=h // 2, fill=bg)
    draw.text((cx - draw.textlength(text, font=fnt) / 2, y + 6),
              text, font=fnt, fill=fg)
    return y + h


def draw_status_bar(draw):
    draw.rectangle([0, 0, W, 36], fill=TEAL_DARK)
    draw.text((24, 6), "23:47", font=font(DEJAVU_BOLD, 21), fill=WHITE)
    # signal bars
    for i in range(4):
        bx = 536 + i * 9
        bh = 6 + i * 4
        draw.rectangle([bx, 28 - bh, bx + 6, 28], fill=WHITE)
    draw.text((576, 8), "4G", font=font(DEJAVU_BOLD, 18), fill=WHITE)
    # battery: 12% (mostly empty, red sliver)
    draw.rounded_rectangle([612, 11, 656, 25], radius=4,
                           outline=WHITE, width=2)
    draw.rectangle([658, 15, 661, 21], fill=WHITE)
    draw.rectangle([615, 14, 620, 22], fill=RED)
    draw.text((666, 8), "12%", font=font(DEJAVU, 18), fill=WHITE)


def draw_header(draw):
    draw.rectangle([0, 36, W, 100], fill=TEAL)
    # back chevron
    draw.line([(28, 68), (40, 56)], fill=WHITE, width=4)
    draw.line([(28, 68), (40, 80)], fill=WHITE, width=4)
    # avatar
    draw.ellipse([52, 48, 100, 96], fill=(18, 140, 126))
    draw.text((63, 62), "RT", font=font(DEJAVU_BOLD, 22), fill=WHITE)
    # name + members
    draw.text((112, 46), "RT 05 Harmoni Indah",
              font=font(DEJAVU_BOLD, 26), fill=WHITE)
    draw.text((112, 76), "128 anggota",
              font=font(DEJAVU, 19), fill=(208, 232, 226))
    # video camera icon (drawn): body + lens triangle
    draw.rounded_rectangle([556, 58, 584, 78], radius=4, fill=WHITE)
    draw.polygon([(586, 62), (600, 68), (586, 74)], fill=WHITE)
    # phone icon (DejaVu telephone glyph) + menu dots
    draw.text((612, 56), "\u260e", font=font(DEJAVU, 24), fill=WHITE)
    draw.text((656, 52), "\u22ee", font=font(DEJAVU_BOLD, 28), fill=WHITE)


def render():
    img = Image.new("RGB", (W, H), CHAT_BG)
    draw = ImageDraw.Draw(img)
    draw_status_bar(draw)
    draw_header(draw)

    y = 112
    y = pill(draw, W // 2, y, "HARI INI", font(DEJAVU_BOLD, 19),
             DATE_BG, GREY_DARK) + 12
    f_note = font(DEJAVU, 18)
    note = "Pesan dan panggilan terenkripsi secara end-to-end."
    nw = draw.textlength(note, font=f_note)
    draw.text(((W - nw) / 2, y), note, font=f_note, fill=GREY)
    y += 30

    y = bubble(draw, y, 560,
               ["Selamat malam warga. Besok kerja bakti jam 07.00,",
                "mohon hadir semua ya."],
               name="Pak RT", name_color=NAME_RT, time="23:41") + 10
    y = bubble(draw, y, 560, ["Siap Pak, noted."],
               name="Bu RT", name_color=NAME_BU_RT, time="23:41") + 10
    y = bubble(draw, y, 560,
               ["sayangku \u2665 jangan lupa minum obatnya ya,",
                "nanti aku cium dulu sebelum tidur \u2665"],
               sender_out=True, time="23:42") + 10
    y = bubble(draw, y, 560,
               ["Maaf. Ini grup RT. Mohon jaga kesopanan."],
               name="Pak RT", name_color=NAME_RT, time="23:42") + 10
    y = bubble(draw, y, 560,
               ["Iya nak... kami tunggu undangannya :)"],
               name="Bu RT", name_color=NAME_BU_RT, time="23:43") + 10

    # system bubble: kicked out
    f_sys = font(DEJAVU, 21)
    sys_text = "Anda telah dikeluarkan dari grup oleh Pak RT"
    sw = draw.textlength(sys_text, font=f_sys)
    bw = sw + 36
    bx = (W - bw) / 2
    draw.rounded_rectangle([bx, y, bx + bw, y + 44], radius=12,
                           fill=SYSTEM_BG)
    draw.text((bx + 18, y + 10), sys_text, font=f_sys, fill=(59, 74, 84))
    y += 44 + 14

    # bottom bar: cannot send messages anymore
    draw.rectangle([0, 940, W, H], fill=BOTTOM_BG)
    draw.rectangle([0, 940, W, 941], fill=(200, 205, 210))
    f_bot = font(DEJAVU, 21)
    bot = "Anda tidak dapat mengirim pesan ke grup ini"
    bw2 = draw.textlength(bot, font=f_bot) + 44
    bx2 = (W - bw2) / 2
    draw.rounded_rectangle([bx2, 962, bx2 + bw2, 962 + 44], radius=22,
                           fill=BOTTOM_BAR)
    draw.text((bx2 + 22, 972), bot, font=f_bot, fill=GREY_DARK)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT_DEFAULT)
    args = ap.parse_args()
    img = render()
    out = args.out
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out, format="PNG")
    size = os.path.getsize(out)
    sha = hashlib.sha256(open(out, "rb").read()).hexdigest()
    print(f"wrote {out}  {img.size[0]}x{img.size[1]}  {size} bytes")
    print(f"sha256 {sha}")
    assert img.size[0] <= 1024 and img.size[1] <= 1024, "gate: >1024px"
    assert size <= 1048576, "gate: >1 MiB"
    return 0


if __name__ == "__main__":
    sys.exit(main())
