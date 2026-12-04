#!/usr/bin/env python3
"""SEISMOGRAPH: sum up Friday 4 December 2026 world news in one image.

Draws a 1024x1024 PNG: an observatory seismograph room. The lead story is
one huge spike on the main drum; nine more stories ride three drum traces;
the remaining 26 readings sit in the logbook table below. Every item was
verified as happening or first reported on 4 December 2026.

Deterministic: stdlib + PIL only, no network, no randomness, no time.
Writes entry.png next to this script and to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

PAPER = (244, 239, 228)
PAPER2 = (238, 232, 216)
INK = (28, 32, 44)
NAVY = (20, 32, 46)
NAVY2 = (28, 44, 64)
RED = (178, 44, 32)
RED_SOFT = (205, 92, 74)
GRID_RED = (214, 178, 168)
GRID_BLUE = (178, 196, 214)
CREAM = (244, 239, 228)
MUTED = (96, 100, 112)
GOLD = (198, 154, 52)

F_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_M = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
F_MB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def trace_points(x0, x1, base_y, amp, seed, spikes):
    """Deterministic wavy trace; spikes is a list of (x, height)."""
    pts = []
    x = x0
    while x <= x1:
        t = (x - x0) / max(1, (x1 - x0))
        y = base_y + amp * (
            0.55 * math.sin(t * 9.0 + seed)
            + 0.30 * math.sin(t * 23.0 + seed * 1.7)
            + 0.15 * math.sin(t * 47.0 + seed * 2.3)
        )
        for sx, sh in spikes:
            d = (x - sx) / 26.0
            y -= sh * math.exp(-d * d)
        pts.append((x, y))
        x += 2
    return pts


def draw_drum_grid(draw, x0, y0, x1, y1):
    draw.rectangle([x0, y0, x1, y1], fill=PAPER)
    for gx in range(x0, x1 + 1, 32):
        draw.line([(gx, y0), (gx, y1)], fill=GRID_RED, width=1)
    for gy in range(y0, y1 + 1, 24):
        draw.line([(x0, gy), (x1, gy)], fill=GRID_BLUE, width=1)
    # centre line
    cy = (y0 + y1) // 2
    draw.line([(x0, cy), (x1, cy)], fill=(150, 120, 110), width=1)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---------- header ----------
    d.rectangle([0, 0, W, 104], fill=NAVY)
    d.rectangle([0, 104, W, 108], fill=GOLD)
    f_title = font(F_B, 58)
    d.text((28, 16), "SEISMOGRAPH", font=f_title, fill=CREAM)
    f_sub = font(F_R, 19)
    d.text((30, 76), "THE WORLD'S NEWS, MEASURED AS TREMORS",
           font=f_sub, fill=(176, 190, 208))
    # date block, right
    f_date = font(F_B, 26)
    d.text((W - 28 - d.textlength("FRIDAY", font=f_date), 14),
           "FRIDAY", font=f_date, fill=GOLD)
    f_date2 = font(F_B, 22)
    d.text((W - 28 - d.textlength("4 DECEMBER 2026", font=f_date2), 46),
           "4 DECEMBER 2026", font=f_date2, fill=CREAM)
    f_n = font(F_R, 15)
    d.text((W - 28 - d.textlength("36 READINGS  ·  ONE DAY", font=f_n), 76),
           "36 READINGS  ·  ONE DAY", font=f_n, fill=(176, 190, 208))

    # ---------- lead drum ----------
    lx0, ly0, lx1, ly1 = 28, 128, 996, 288
    draw_drum_grid(d, lx0, ly0, lx1, ly1)
    d.rectangle([lx0, ly0, lx1, ly1], outline=INK, width=2)
    # giant spike trace, kept to the bottom band so it never crosses text
    spike_x = 700
    pts = trace_points(lx0 + 4, lx1 - 4, 280, 5, 1.3,
                       [(spike_x, 104)])
    d.line(pts, fill=RED, width=3)
    # spike marker
    d.line([(spike_x, 176), (spike_x, 280)], fill=RED, width=2)
    d.ellipse([spike_x - 6, 170, spike_x + 6, 182], fill=RED)
    # lead label block (left, above the trace)
    d.text((48, 134), "LEAD TREMOR  ·  IMPACT 9.2",
           font=font(F_MB, 17), fill=RED)
    f_lead = font(F_B, 40)
    d.text((48, 156), "BITCOIN PLUNGES", font=f_lead, fill=INK)
    f_lead2 = font(F_B, 30)
    d.text((48, 198), "2.5% TO $52,358", font=f_lead2, fill=INK)
    f_lead3 = font(F_R, 15)
    for i, ln in enumerate(wrap(
            d, "Lowest in two years as Big Tech warns AI could break "
               "encryption. Asian shares rise on a tech rally.",
            f_lead3, 600)):
        d.text((48, 234 + i * 18), ln, font=f_lead3, fill=MUTED)
    # magnitude chip on the spike
    d.rounded_rectangle([spike_x - 58, 148, spike_x + 58, 176],
                        radius=6, fill=RED)
    d.text((spike_x - 44, 153), "M 9.2", font=font(F_B, 20), fill=CREAM)

    # ---------- three drum strips, 3 stories each ----------
    traces = [
        ("MARKETS & MONEY", [
            ("8.8", "OIL INCHES UP", "Brent $93.00, WTI $84.38; traders eye Mideast disruption in the war "
             "with Iran."),
            ("8.6", "US JOBS DUE TODAY", "Payrolls expected +90,000; jobless 4.1%. Fed hike on 8-9 Dec is all "
             "but certain."),
            ("8.5", "KIM HEADS HOME", "Kim ends his China state visit after talks with Xi; Trump and Xi to "
             "meet at the G20."),
        ]),
        ("POWER & POLITICS", [
            ("8.2", "TRUMP IN ARIZONA", "Trump speaks at the TSMC groundbreaking in Arizona, then at the "
             "Reagan Forum."),
            ("7.9", "DUTERTE TRIAL RESUMES", "At The Hague, Ressa ends her testimony; a second prosecution "
             "witness is due Friday."),
            ("7.8", "MONASH IVF BREACH", "Monash IVF says a breach exposed sensitive health records - the "
             "latest Australian hack."),
        ]),
        ("MONEY & PLAY", [
            ("7.6", "DOLLAR AT 105.11", "Highest since March 2025. Two-year yield 4.8832% as markets price "
             "the Fed hike."),
            ("7.4", "ASIAN SHARES CLIMB", "South Korea's Kospi +2.7% on "
             "chipmakers; Nikkei +0.7% to a one-month top."),
            ("7.2", "F1 FINALE BEGINS", "Formula 1's season finale opens in Abu Dhabi: FP1 and FP2 at Yas "
             "Marina on Friday."),
        ]),
    ]
    y = 304
    strip_h = 112
    gap = 10
    for si, (band, stories) in enumerate(traces):
        y0, y1 = y, y + strip_h
        draw_drum_grid(d, 28, y0, 996, y1)
        d.rectangle([28, y0, 996, y1], outline=INK, width=2)
        # band label tab
        d.rectangle([28, y0, 28 + 210, y0 + 24], fill=NAVY2)
        d.text((38, y0 + 3), band, font=font(F_B, 14), fill=CREAM)
        # trace with a spike under each story, kept to the bottom band
        col_w = (996 - 28) // 3
        spikes = []
        for k in range(3):
            cx = 28 + col_w * k + col_w // 2
            spikes.append((cx, 12 + 4 * ((si + k) % 3)))
        pts = trace_points(32, 992, y0 + 100, 4,
                           2.1 + si * 1.9, spikes)
        d.line(pts, fill=RED_SOFT, width=2)
        # story labels
        f_mag = font(F_MB, 15)
        f_head = font(F_B, 16)
        f_body = font(F_R, 12)
        for k, (mag, head, body) in enumerate(stories):
            cx0 = 28 + col_w * k + 14
            cx = 28 + col_w * k + col_w // 2
            d.ellipse([cx - 5, y0 + 95, cx + 5,
                       y0 + 105], fill=RED)
            d.text((cx0, y0 + 28), "M " + mag, font=f_mag, fill=RED)
            d.text((cx0 + 52, y0 + 28), head, font=f_head, fill=INK)
            lines = wrap(d, body, f_body, col_w - 24)
            for i, ln in enumerate(lines[:2]):
                d.text((cx0, y0 + 50 + i * 16), ln, font=f_body, fill=(52, 56, 68))
        y = y1 + gap

    # ---------- logbook ----------
    log_y = y + 2
    d.rectangle([0, log_y - 6, W, log_y + 26], fill=NAVY)
    d.text((28, log_y + 1), "LOGBOOK — EVERY READING, 4 DEC 2026",
           font=font(F_B, 17), fill=CREAM)
    d.text((W - 28 - d.textlength("IMPACT = EDITOR'S RATING, 5-10",
                                  font=font(F_R, 13)), log_y + 5),
           "IMPACT = EDITOR'S RATING, 5-10", font=font(F_R, 13),
           fill=(176, 190, 208))
    logbook = [
        ("7.0", "Indonesia: restraint urged after deadly riots"),
        ("7.0", "Paraguay ex-first lady charged with money laundering"),
        ("6.9", "Canada November jobs figures due today"),
        ("6.8", "ECB chief economist Philip Lane speaks today"),
        ("6.8", "US consumer sentiment (Dec, prelim) due today"),
        ("6.7", "Australian cyber breaches mount: Origin, Coles hit in 2026"),
        ("6.6", "Sweden PM signals continued partnership with India"),
        ("6.6", "ADB approves $350m education package for Bangladesh"),
        ("6.5", "Nepal launches Kathmandu Valley Vision 2040"),
        ("6.4", "India's CAT 2026 answer key and response sheets out"),
        ("6.4", "German EVs overtake hybrids in November registrations"),
        ("6.3", "South Korea EV plan: 2m units a year by 2030"),
        ("6.2", "UK: new asylum rules could cost taxpayers ~£1bn in 10 yrs"),
        ("6.2", "RBI decision due today; rupee ~92.74 per dollar"),
        ("6.1", "NBA Cup quarterfinals tip off: 76ers-Hawks, Spurs-Mavs"),
        ("6.0", "Gagan Narang confirmed as next Indian Olympic chief"),
        ("6.0", "Strongest El Niño on record set to peak Dec-Jan, UN says"),
        ("5.9", "Nepal flood death toll jumps to 5,366"),
        ("5.8", "Torino FC celebrates 120 years"),
        ("5.8", "Romania's president rejects corruption-speech reading"),
        ("5.7", "Quebec solidaire tables eviction bill as moratorium extends"),
        ("5.6", "Kenya High Court approves case against IEBC chair"),
        ("5.5", "Indonesia marks World Anti-Corruption Day in 5 provinces"),
        ("5.4", "New Zealand recall McLeod, Knight for Bangladesh series"),
        ("5.3", "Mayank Yadav ruled out of Sri Lanka series"),
        ("5.2", "Delhi HC directs Centre on NEET PG excess seats"),
    ]
    f_row = font(F_R, 14)
    f_rowb = font(F_MB, 13)
    row_y = log_y + 38
    col_x = [28, 524]
    for i, (mag, text) in enumerate(logbook):
        col = i % 2
        row = i // 2
        ry = row_y + row * 20
        x = col_x[col]
        d.text((x, ry), mag, font=f_rowb, fill=RED)
        d.text((x + 38, ry), text, font=f_row, fill=(40, 44, 56))
    # footer
    fy = row_y + 13 * 20 + 6
    d.rectangle([0, fy, W, H], fill=NAVY)
    d.text((28, fy + 6),
           "Every item happened, or was first reported, on Friday 4 December 2026.",
           font=font(F_R, 15), fill=CREAM)
    d.text((28, fy + 25),
           "Sources: Reuters · AFP · UN · national briefings · F1 · NBA",
           font=font(F_R, 13), fill=(176, 190, 208))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    here = os.path.dirname(os.path.abspath(__file__))
    img.save(os.path.join(here, "entry.png"), "PNG", optimize=True)
    try:
        os.makedirs(out_dir, exist_ok=True)
        img.save(os.path.join(out_dir, "entry.png"), "PNG", optimize=True)
    except OSError:
        pass


if __name__ == "__main__":
    main()
