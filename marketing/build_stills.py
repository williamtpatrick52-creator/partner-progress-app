#!/usr/bin/env python3
"""Generate 5 vertical 1080x1920 still frames for the GreenLine TikTok video.
Uses only real GreenLine game screenshots. Text kept inside TikTok-safe margins."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H = 1080, 1920
ASSETS = "/home/user/partner-progress-app/static/uploads/greenline"
OUT = "/tmp/claude-0/-home-user-partner-progress-app/6a2bffe6-4cea-5b69-81bb-95251557ed0e/scratchpad/stills"
os.makedirs(OUT, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG  = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# Brand palette
GREEN      = (60, 210, 110)
GREEN_DK   = (18, 40, 26)
LIME       = (150, 240, 120)
WHITE      = (245, 248, 245)
INK        = (10, 16, 12)

# TikTok-safe text band: keep critical text within these bounds
SAFE_L, SAFE_R = 96, W - 96          # ~9% side margins
SAFE_T, SAFE_B = 210, 1470           # avoid top status + bottom caption/buttons

def font(sz, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, sz)

def measure(draw, text, fnt):
    b = draw.textbbox((0, 0), text, font=fnt)
    return b[2] - b[0], b[3] - b[1], b[1]

def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if measure(draw, t, fnt)[0] <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_center_text(draw, cx, top, lines, fnt, fill=WHITE, line_gap=14,
                     shadow=True, outline=3):
    y = top
    for ln in lines:
        tw, th, off = measure(draw, ln, fnt)
        x = cx - tw / 2
        if shadow:
            for dx, dy in ((0, 5),):
                draw.text((x + dx, y - off + dy), ln, font=fnt, fill=(0, 0, 0, 200))
        if outline:
            for dx in range(-outline, outline + 1):
                for dy in range(-outline, outline + 1):
                    if dx or dy:
                        draw.text((x + dx, y - off + dy), ln, font=fnt, fill=(6, 12, 8))
        draw.text((x, y - off), ln, font=fnt, fill=fill)
        y += th + line_gap
    return y

def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=radius, fill=255)
    return m

def make_background(shot):
    """Blurred, darkened cover of the screenshot -> full 1080x1920 ambient bg."""
    iw, ih = shot.size
    scale = max(W / iw, H / ih) * 1.08
    bg = shot.resize((int(iw * scale), int(ih * scale)), Image.LANCZOS)
    bx = (bg.width - W) // 2
    by = (bg.height - H) // 2
    bg = bg.crop((bx, by, bx + W, by + H))
    bg = bg.filter(ImageFilter.GaussianBlur(42))
    bg = ImageEnhance.Brightness(bg).enhance(0.42)
    bg = ImageEnhance.Color(bg).enhance(0.9)
    bg = bg.convert("RGBA")
    # deep-green tint + top/bottom scrims for text legibility
    tint = Image.new("RGBA", (W, H), (16, 34, 22, 90))
    bg = Image.alpha_composite(bg, tint)
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for y in range(H):
        if y < 560:
            a = int(150 * (1 - y / 560))
        elif y > H - 420:
            a = int(150 * ((y - (H - 420)) / 420))
        else:
            a = 0
        sd.line([(0, y), (W, y)], fill=(4, 10, 7, a))
    bg = Image.alpha_composite(bg, scrim)
    return bg

def place_card(base, shot, top, card_w=968, radius=34):
    iw, ih = shot.size
    card_h = int(card_w * ih / iw)
    card = shot.resize((card_w, card_h), Image.LANCZOS).convert("RGBA")
    mask = rounded_mask((card_w, card_h), radius)
    x = (W - card_w) // 2
    # drop shadow
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([x - 6, top + 12, x + card_w + 6, top + card_h + 20],
                         radius=radius + 6, fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    base.alpha_composite(sh)
    base.paste(card, (x, top), mask)
    # green border
    bd = ImageDraw.Draw(base)
    bd.rounded_rectangle([x, top, x + card_w, top + card_h], radius=radius,
                         outline=(70, 220, 120, 235), width=4)
    return top + card_h

def brand_pill(draw, cx, cy, text="GREENLINE CONTRACTORS"):
    fnt = font(30)
    tw, th, off = measure(draw, text, fnt)
    padx, pady = 30, 16
    x0, y0 = cx - tw / 2 - padx, cy - th / 2 - pady
    x1, y1 = cx + tw / 2 + padx, cy + th / 2 + pady
    draw.rounded_rectangle([x0, y0, x1, y1], radius=(y1 - y0) / 2,
                           fill=(14, 30, 20, 235), outline=(70, 220, 120, 255), width=3)
    draw.text((cx - tw / 2, cy - th / 2 - off), text, font=fnt, fill=(150, 240, 150))

def beat(name, shot_file, headline, sub=None, cta=None, pill=True,
         head_size=82, head_top=300, card_top=612, headline_color=WHITE):
    shot = Image.open(os.path.join(ASSETS, shot_file)).convert("RGB")
    base = make_background(shot)
    d = ImageDraw.Draw(base)
    cx = W // 2
    if pill:
        brand_pill(d, cx, 236)
    hf = font(head_size)
    lines = wrap(d, headline, hf, SAFE_R - SAFE_L)
    draw_center_text(d, cx, head_top, lines, hf, fill=headline_color, line_gap=10)
    place_card(base, shot, card_top)
    if sub:
        sf = font(40, bold=True)
        sl = wrap(d, sub, sf, SAFE_R - SAFE_L)
        draw_center_text(d, cx, 1360, sl, sf, fill=(200, 240, 205), line_gap=8, outline=2)
    if cta:
        cf = font(46)
        cl = wrap(d, cta, cf, SAFE_R - SAFE_L)
        draw_center_text(d, cx, 1360, cl, cf, fill=LIME, line_gap=8)
    out = os.path.join(OUT, name + ".png")
    base.convert("RGB").save(out, quality=95)
    print("wrote", out, base.size)

# ---- 5 beats ----
# 1) HOOK  (0-3.5s)  hero art
beat("01_hook", "01_hero.jpeg",
     "Could you build a landscaping empire?",
     head_size=76, head_top=300, card_top=640)

# 2) START (3.5-7.5s) mowing gameplay - Push Mower, Day 1
beat("02_start", "03_mowing.jpeg",
     "Start with one mower.",
     sub="Day 1 · One push mower · $1,000",
     head_size=86, head_top=320, card_top=660)

# 3) PROGRESSION (7.5-12s) business/upgrades
beat("03_grow", "05_business.jpeg",
     "Take jobs. Upgrade. Hire a crew.",
     head_size=80, head_top=300, card_top=640)

# 4) BIGGER JOBS (12-16.5s) snow plowing commercial
beat("04_bigger", "04_snow.jpeg",
     "Grow into a full company.",
     sub="Landscaping · Lawn Care · Snow Removal",
     head_size=84, head_top=320, card_top=660)

# 5) TITLE / CTA (16.5-21.5s) menu / title screen
beat("05_cta", "02_menu.jpeg",
     "Play GreenLine Contractors",
     cta="FREE · Link in bio",
     pill=True, head_size=78, head_top=300, card_top=660)

print("done")
