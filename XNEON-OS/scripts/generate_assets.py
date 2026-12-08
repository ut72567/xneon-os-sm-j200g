#!/usr/bin/env python3
"""Generate original XNEON OS visual, bootanimation, wallpaper, icon, and audio assets."""

import math
import os
import shutil
import struct
import subprocess
import wave
import zipfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ASSETS_DIR = "/workspace/xneon-os-sm-j200g/XNEON-OS/assets"
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")
BRAND_DIR = os.path.join(ASSETS_DIR, "brand")
BOOT_DIR = os.path.join(ASSETS_DIR, "bootanimation")
WALL_DIR = os.path.join(ASSETS_DIR, "wallpapers")
AUDIO_DIR = os.path.join(ASSETS_DIR, "audio")


def draw_rounded_rect(draw: ImageDraw.ImageDraw, xy, radius: float, fill=None, outline=None, width: int = 1):
    """Pillow 7.0-compatible rounded rectangle helper."""
    x0, y0, x1, y1 = [float(v) for v in xy]
    r = min(float(radius), (x1 - x0) / 2.0, (y1 - y0) / 2.0)
    if fill is not None:
        draw.rectangle([x0 + r, y0, x1 - r, y1], fill=fill)
        draw.rectangle([x0, y0 + r, x1, y1 - r], fill=fill)
        for cx, cy in [(x0, y0), (x1 - 2 * r, y0), (x0, y1 - 2 * r), (x1 - 2 * r, y1 - 2 * r)]:
            draw.ellipse([cx, cy, cx + 2 * r, cy + 2 * r], fill=fill)
    if outline is not None:
        draw.arc([x0, y0, x0 + 2 * r, y0 + 2 * r], 180, 270, fill=outline, width=width)
        draw.arc([x1 - 2 * r, y0, x1, y0 + 2 * r], 270, 360, fill=outline, width=width)
        draw.arc([x0, y1 - 2 * r, x0 + 2 * r, y1], 90, 180, fill=outline, width=width)
        draw.arc([x1 - 2 * r, y1 - 2 * r, x1, y1], 0, 90, fill=outline, width=width)
        draw.line([(x0 + r, y0), (x1 - r, y0)], fill=outline, width=width)
        draw.line([(x0 + r, y1), (x1 - r, y1)], fill=outline, width=width)
        draw.line([(x0, y0 + r), (x0, y1 - r)], fill=outline, width=width)
        draw.line([(x1, y0 + r), (x1, y1 - r)], fill=outline, width=width)


def draw_centered_text(draw: ImageDraw.ImageDraw, cx: float, cy: float, text: str, font, fill):
    """Pillow 7.0-compatible centered text helper."""
    tw, th = draw.textsize(text, font=font)
    draw.text((cx - tw / 2.0, cy - th / 2.0), text, font=font, fill=fill)


def draw_xneon_emblem(draw: ImageDraw.ImageDraw, cx: float, cy: float, radius: float,
                      primary=(0, 229, 255, 255), secondary=(0, 245, 160, 255),
                      glow_alpha: float = 1.0):
    """Draw the geometric XNEON prism X emblem centered at (cx, cy)."""
    # Outer precision octagon ring
    ring_pts = []
    for i in range(8):
        ang = math.radians(22.5 + i * 45)
        ring_pts.append((cx + math.cos(ang) * radius, cy + math.sin(ang) * radius))
    ring_col = (primary[0], primary[1], primary[2], int(190 * glow_alpha))
    draw.polygon(ring_pts, outline=ring_col)
    # Thicker inner octagonal stroke
    for dr in (-1.5, 0, 1.5):
        pts = [(cx + math.cos(math.radians(22.5 + i * 45)) * (radius + dr),
                cy + math.sin(math.radians(22.5 + i * 45)) * (radius + dr)) for i in range(8)]
        draw.polygon(pts, outline=ring_col)

    # Diagonal prism strokes forming "X"
    s = radius * 0.56
    t = radius * 0.14
    # Main cyan slash (top-left to bottom-right)
    slash1 = [
        (cx - s, cy - s + t),
        (cx - s + t, cy - s),
        (cx + s, cy + s - t),
        (cx + s - t, cy + s),
    ]
    draw.polygon(slash1, fill=(primary[0], primary[1], primary[2], int(245 * glow_alpha)))

    # Counter slash (bottom-left to top-right) split into upper-right & lower-left blades
    slash2_a = [
        (cx + s - t, cy - s),
        (cx + s, cy - s + t),
        (cx + t * 0.65, cy - t * 0.65),
        (cx - t * 0.65, cy - t * 0.65),
    ]
    slash2_b = [
        (cx - s, cy + s - t),
        (cx - s + t, cy + s),
        (cx + t * 0.65, cy + t * 0.65),
        (cx - t * 0.65, cy + t * 0.65),
    ]
    sec_col = (secondary[0], secondary[1], secondary[2], int(235 * glow_alpha))
    draw.polygon(slash2_a, fill=sec_col)
    draw.polygon(slash2_b, fill=sec_col)

    # Center diamond core
    c = radius * 0.13
    core = [(cx, cy - c), (cx + c, cy), (cx, cy + c), (cx - c, cy)]
    draw.polygon(core, fill=(244, 247, 251, int(255 * glow_alpha)))


def generate_brand_icons():
    os.makedirs(BRAND_DIR, exist_ok=True)
    # 512x512 master emblem (transparent background & dark app icon)
    ss = 1024
    # 1. Transparent emblem
    img = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    draw_xneon_emblem(d, ss / 2, ss / 2, ss * 0.40)
    master = img.resize((512, 512), Image.LANCZOS)
    master.save(os.path.join(BRAND_DIR, "xneon_emblem_512.png"))

    # 2. Dark squircle app icon
    icon = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(icon, "RGBA")
    pad = int(ss * 0.06)
    draw_rounded_rect(idraw, [pad, pad, ss - pad, ss - pad], radius=int(ss * 0.22),
                      fill=(11, 14, 20, 255), outline=(0, 229, 255, 160), width=10)
    # Subtle glow behind core
    glow = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow, "RGBA")
    gdraw.ellipse([ss * 0.22, ss * 0.22, ss * 0.78, ss * 0.78], fill=(0, 229, 255, 42))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=48))
    icon = Image.alpha_composite(icon, glow)
    idraw = ImageDraw.Draw(icon, "RGBA")
    draw_xneon_emblem(idraw, ss / 2, ss / 2, ss * 0.30)

    for sz in (512, 192, 144, 96, 72, 48):
        icon.resize((sz, sz), Image.LANCZOS).save(os.path.join(BRAND_DIR, f"xneon_icon_{sz}.png"))
    print("Generated brand emblems and icons in", BRAND_DIR)


def generate_bootanimation():
    os.makedirs(BOOT_DIR, exist_ok=True)
    frames_root = os.path.join(BOOT_DIR, "frames")
    if os.path.exists(frames_root):
        shutil.rmtree(frames_root)
    for p in ("part0", "part1", "part2"):
        os.makedirs(os.path.join(frames_root, p), exist_ok=True)

    W, H = 540, 240
    font_title = ImageFont.truetype(os.path.join(FONTS_DIR, "Roboto-Bold.ttf"), 32)
    font_sub = ImageFont.truetype(os.path.join(FONTS_DIR, "Roboto-Medium.ttf"), 13)

    def render_frame(emblem_alpha: float, text_alpha: float, pulse: float, scan_x: float) -> Image.Image:
        img = Image.new("RGB", (W, H), (0, 0, 0))
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay, "RGBA")

        # Subtle horizon energy line
        line_a = int(140 * text_alpha * (0.7 + 0.3 * pulse))
        d.line([(90, 188), (450, 188)], fill=(0, 229, 255, line_a), width=1)
        # Moving cyan pulse dot along horizon
        px = 90 + (450 - 90) * scan_x
        d.ellipse([px - 18, 186, px + 18, 190], fill=(0, 245, 160, int(190 * text_alpha)))

        # Emblem centered upper-middle
        draw_xneon_emblem(d, W / 2, 74, 42 + 2.0 * pulse, glow_alpha=emblem_alpha)

        # "XNEON OS" wordmark
        if text_alpha > 0.02:
            ta = int(255 * text_alpha)
            ca = int(230 * text_alpha)
            draw_centered_text(d, W / 2, 148, "XNEON  OS", font=font_title, fill=(244, 247, 251, ta))
            draw_centered_text(d, W / 2, 208, "W E   I N V E N T .", font=font_sub, fill=(0, 229, 255, ca))

        comp = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
        # Convert to 8-bit adaptive palette PNG to keep bootanimation compact & fast on 1 GB RAM
        return comp.quantize(colors=64, method=Image.MEDIANCUT)

    # part0: 30 frames (1.0s fade-in + assembly)
    for i in range(30):
        t = i / 29.0
        ease = 1.0 - (1.0 - t) ** 3
        emblem_a = min(1.0, ease * 1.25)
        text_a = max(0.0, min(1.0, (t - 0.25) / 0.75))
        fr = render_frame(emblem_a, text_a, 0.0, t)
        fr.save(os.path.join(frames_root, "part0", f"{i:05d}.png"), optimize=True)

    # part1: 36 frames (1.2s smooth breathing loop while system boots)
    for i in range(36):
        ph = i / 36.0
        pulse = 0.5 + 0.5 * math.sin(ph * 2 * math.pi)
        fr = render_frame(1.0, 1.0, pulse, ph)
        fr.save(os.path.join(frames_root, "part1", f"{i:05d}.png"), optimize=True)

    # part2: 12 frames (clean settle out)
    for i in range(12):
        t = i / 11.0
        fr = render_frame(1.0 - 0.25 * t, 1.0 - 0.25 * t, 0.0, 0.5)
        fr.save(os.path.join(frames_root, "part2", f"{i:05d}.png"), optimize=True)

    desc_txt = "540 240 30\np 1 0 part0\np 0 0 part1\np 1 0 part2\n"
    with open(os.path.join(frames_root, "desc.txt"), "w", encoding="ascii", newline="\n") as f:
        f.write(desc_txt)

    out_zip = os.path.join(BOOT_DIR, "bootanimation.zip")
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_STORED) as z:
        z.write(os.path.join(frames_root, "desc.txt"), "desc.txt")
        for part in ("part0", "part1", "part2"):
            pdir = os.path.join(frames_root, part)
            for fn in sorted(os.listdir(pdir)):
                z.write(os.path.join(pdir, fn), f"{part}/{fn}")
    shutil.rmtree(frames_root)
    print(f"Generated bootanimation.zip: {os.path.getsize(out_zip)} bytes")


def generate_wallpaper_image(style: str, w: int, h: int, accent: tuple, secondary: tuple) -> Image.Image:
    """Procedurally render crisp OLED-dark geometric XNEON wallpapers."""
    img = Image.new("RGBA", (w, h), (4, 6, 10, 255))
    d = ImageDraw.Draw(img, "RGBA")

    # Subtle vertical gradient
    for y in range(0, h, 4):
        frac = y / float(h)
        r = int(2 + 8 * math.sin(frac * math.pi))
        g = int(4 + 12 * math.sin(frac * math.pi))
        b = int(8 + 20 * math.sin(frac * math.pi))
        d.rectangle([0, y, w, y + 4], fill=(r, g, b, 255))

    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow, "RGBA")

    if style == "horizon":
        gd.ellipse([-w * 0.2, h * 0.34, w * 1.2, h * 0.66], fill=(*accent, 52))
        gd.ellipse([w * 0.1, h * 0.42, w * 0.9, h * 0.58], fill=(*secondary, 44))
        glow = glow.filter(ImageFilter.GaussianBlur(radius=w * 0.11))
        img = Image.alpha_composite(img, glow)
        d = ImageDraw.Draw(img, "RGBA")
        # Precision horizon arcs
        for k in range(5):
            dy = k * (h * 0.018)
            d.arc([-w * 0.4, h * 0.45 + dy, w * 1.4, h * 0.95 + dy], 200, 340,
                  fill=(*accent, 140 - k * 24), width=max(2, w // 270))
        draw_xneon_emblem(d, w * 0.5, h * 0.44, w * 0.15, (*accent, 210), (*secondary, 200), glow_alpha=0.85)
    elif style == "matrix_grid":
        gd.ellipse([w * 0.1, h * 0.18, w * 0.9, h * 0.55], fill=(*accent, 45))
        glow = glow.filter(ImageFilter.GaussianBlur(radius=w * 0.12))
        img = Image.alpha_composite(img, glow)
        d = ImageDraw.Draw(img, "RGBA")
        vy = h * 0.46
        for i in range(-8, 9):
            d.line([(w * 0.5 + i * w * 0.04, vy), (w * 0.5 + i * w * 0.28, h)], fill=(*accent, 70), width=2)
        for j in range(1, 14):
            yy = vy + (h - vy) * ((j / 14.0) ** 1.8)
            d.line([(0, yy), (w, yy)], fill=(*secondary, 65), width=2)
        d.line([(0, vy), (w, vy)], fill=(*accent, 180), width=3)
    elif style == "wave":
        gd.ellipse([w * 0.05, h * 0.25, w * 0.95, h * 0.75], fill=(*accent, 40))
        glow = glow.filter(ImageFilter.GaussianBlur(radius=w * 0.13))
        img = Image.alpha_composite(img, glow)
        d = ImageDraw.Draw(img, "RGBA")
        for n in range(9):
            pts = []
            for x in range(0, w + 20, 20):
                y = h * 0.5 + math.sin(x / (w * 0.22) + n * 0.45) * (h * 0.11) + (n - 4) * (h * 0.018)
                pts.append((x, y))
            col = accent if n % 2 == 0 else secondary
            d.line(pts, fill=(*col, 130 - abs(n - 4) * 18), width=3)
    elif style == "core":
        cx, cy = w * 0.5, h * 0.48
        gd.ellipse([cx - w * 0.35, cy - w * 0.35, cx + w * 0.35, cy + w * 0.35], fill=(*accent, 65))
        glow = glow.filter(ImageFilter.GaussianBlur(radius=w * 0.10))
        img = Image.alpha_composite(img, glow)
        d = ImageDraw.Draw(img, "RGBA")
        for r_mul, a in [(0.38, 60), (0.30, 100), (0.22, 160), (0.14, 210)]:
            r = w * r_mul
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(*accent, a), width=3)
        draw_xneon_emblem(d, cx, cy, w * 0.12, (*accent, 230), (*secondary, 220))
    elif style == "monolith":
        gd.rectangle([w * 0.25, h * 0.2, w * 0.75, h * 0.8], fill=(*accent, 28))
        glow = glow.filter(ImageFilter.GaussianBlur(radius=w * 0.12))
        img = Image.alpha_composite(img, glow)
        d = ImageDraw.Draw(img, "RGBA")
        bars = [(0.16, 0.28, 0.34, 0.76), (0.37, 0.18, 0.63, 0.84), (0.66, 0.32, 0.84, 0.72)]
        for idx, (x0, y0, x1, y1) in enumerate(bars):
            draw_rounded_rect(d, [w * x0, h * y0, w * x1, h * y1], radius=16,
                              fill=(12, 16, 24, 230), outline=(*(accent if idx == 1 else secondary), 150), width=3)
    elif style == "orbital":
        cx, cy = w * 0.5, h * 0.45
        gd.ellipse([cx - w * 0.3, cy - w * 0.3, cx + w * 0.3, cy + w * 0.3], fill=(*accent, 45))
        glow = glow.filter(ImageFilter.GaussianBlur(radius=w * 0.10))
        img = Image.alpha_composite(img, glow)
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(1, 7):
            r = w * (0.09 * k)
            d.arc([cx - r, cy - r, cx + r, cy + r], k * 35, k * 35 + 250, fill=(*accent, 180 - k * 20), width=3)
        for s in range(60):
            sx = ((s * 173) % 97) / 97.0 * w
            sy = ((s * 311) % 89) / 89.0 * h
            d.ellipse([sx, sy, sx + 3, sy + 3], fill=(220, 240, 255, 110))
    elif style == "circuit":
        for i in range(12):
            x = w * (0.08 + 0.08 * i)
            y1 = h * (0.15 + (i % 4) * 0.12)
            y2 = h * (0.85 - (i % 3) * 0.12)
            col = accent if i % 2 == 0 else secondary
            d.line([(x, y1), (x, y2)], fill=(*col, 75), width=2)
            d.ellipse([x - 5, y1 - 5, x + 5, y1 + 5], fill=(*col, 160))
            d.ellipse([x - 5, y2 - 5, x + 5, y2 + 5], fill=(*col, 160))
    else:  # pure_oled
        cx, cy = w * 0.5, h * 0.5
        gd.rectangle([w * 0.46, h * 0.25, w * 0.54, h * 0.75], fill=(*accent, 55))
        glow = glow.filter(ImageFilter.GaussianBlur(radius=w * 0.08))
        img = Image.alpha_composite(img, glow)
        d = ImageDraw.Draw(img, "RGBA")
        d.line([(w * 0.5, h * 0.22), (w * 0.5, h * 0.78)], fill=(*accent, 220), width=4)

    return img.convert("RGB")


def generate_wallpapers():
    os.makedirs(WALL_DIR, exist_ok=True)
    # Default ROM wallpaper (540x960 for hdpi and 1080x1920 for nodpi)
    wp_540 = generate_wallpaper_image("horizon", 540, 960, (0, 229, 255), (0, 245, 160))
    wp_540.save(os.path.join(WALL_DIR, "default_wallpaper_540.png"), optimize=True)
    wp_1080 = generate_wallpaper_image("horizon", 1080, 1920, (0, 229, 255), (0, 245, 160))
    wp_1080.save(os.path.join(WALL_DIR, "default_wallpaper_1080.png"), optimize=True)

    # 10 wallpapers matching Backgrounds.apk slots (stored at compact 720x1280 JPEG q88 for fast load on 1GB RAM)
    specs = [
        ("abstract_ink", "horizon", (0, 229, 255), (0, 245, 160)),
        ("abstract_orderofchaos", "matrix_grid", (0, 229, 255), (124, 77, 255)),
        ("abstract_spacestory", "wave", (0, 245, 160), (0, 229, 255)),
        ("nature_ice", "core", (0, 229, 255), (180, 245, 255)),
        ("nature_nebula", "core", (157, 107, 255), (0, 229, 255)),
        ("nature_night", "orbital", (0, 229, 255), (0, 184, 212)),
        ("nature_sea", "wave", (0, 200, 255), (0, 245, 160)),
        ("space_riseup", "core", (255, 179, 0), (255, 111, 0)),
        ("urban_dayroad", "monolith", (255, 77, 109), (0, 229, 255)),
        ("urban_nightroad", "circuit", (0, 229, 255), (0, 245, 160)),
    ]
    for name, style, c1, c2 in specs:
        full = generate_wallpaper_image(style, 720, 1280, c1, c2)
        full.save(os.path.join(WALL_DIR, f"{name}.jpg"), "JPEG", quality=88, optimize=True)
        thumb = full.resize((270, 480), Image.LANCZOS)
        thumb.save(os.path.join(WALL_DIR, f"{name}_small.jpg"), "JPEG", quality=82, optimize=True)
    print("Generated XNEON default and Backgrounds pack wallpapers in", WALL_DIR)


def write_wav_and_ogg(filename: str, samples: list, sr: int = 44100):
    wav_path = os.path.join(AUDIO_DIR, filename + ".wav")
    ogg_path = os.path.join(AUDIO_DIR, filename + ".ogg")
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for s in samples:
            val = max(-32767, min(32767, int(s * 32767)))
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))
    subprocess.run(["oggenc", "-Q", "-q", "4", "-o", ogg_path, wav_path], check=True)
    os.remove(wav_path)


def synth_note(freq: float, dur: float, amp: float = 0.35, sr: int = 44100) -> list:
    n = int(dur * sr)
    out = []
    for i in range(n):
        t = i / sr
        env = min(1.0, t / 0.012) * math.exp(-3.8 * t / max(dur, 0.05))
        sig = (0.72 * math.sin(2 * math.pi * freq * t)
               + 0.20 * math.sin(2 * math.pi * (freq * 2.0) * t)
               + 0.08 * math.sin(2 * math.pi * (freq * 3.0) * t))
        out.append(amp * env * sig)
    return out


def generate_audio():
    os.makedirs(AUDIO_DIR, exist_ok=True)
    sr = 44100
    # 1. Ringtone: Xneon_Pulse (clean futuristic C# minor9 arpeggio loop)
    notes = [554.37, 659.25, 830.61, 987.77, 830.61, 659.25, 1108.73, 830.61]
    ring = []
    for f in notes * 2:
        ring.extend(synth_note(f, 0.22, 0.38, sr))
    ring.extend([0.0] * int(0.45 * sr))
    write_wav_and_ogg("Xneon_Pulse", ring, sr)

    # 2. Notification: Xneon_Chime (two-tone crisp harmonic chime)
    notif = synth_note(880.0, 0.16, 0.36, sr) + synth_note(1318.51, 0.42, 0.34, sr)
    write_wav_and_ogg("Xneon_Chime", notif, sr)

    # 3. Alarm: Xneon_Horizon (warm rising triad)
    alarm = []
    for f in [440.0, 554.37, 659.25, 880.0]:
        alarm.extend(synth_note(f, 0.35, 0.40, sr))
    alarm.extend([0.0] * int(0.35 * sr))
    write_wav_and_ogg("Xneon_Horizon", alarm * 2, sr)

    # 4. UI sounds
    write_wav_and_ogg("Effect_Tick", synth_note(1400.0, 0.025, 0.20, sr), sr)
    write_wav_and_ogg("Lock", synth_note(620.0, 0.06, 0.24, sr) + synth_note(440.0, 0.09, 0.22, sr), sr)
    write_wav_and_ogg("Unlock", synth_note(520.0, 0.06, 0.22, sr) + synth_note(780.0, 0.10, 0.25, sr), sr)
    write_wav_and_ogg("ChargingStarted", synth_note(659.25, 0.10, 0.26, sr) + synth_note(987.77, 0.22, 0.28, sr), sr)
    write_wav_and_ogg("LowBattery", synth_note(523.25, 0.14, 0.28, sr) + synth_note(392.0, 0.24, 0.28, sr), sr)
    print("Generated XNEON OGG audio suite in", AUDIO_DIR)


if __name__ == "__main__":
    generate_brand_icons()
    generate_bootanimation()
    generate_wallpapers()
    generate_audio()
