#!/usr/bin/env python3
"""Generate the Kiwi OS artwork from design/tokens.json.

    python3 scripts/gen-artwork.py        (or: make artwork)

Creates:
  artwork/logo/          monogram, wordmark and lockup SVGs (text converted to outlines)
  artwork/icons/         app icon SVGs (Lucide glyphs on the Kiwi tile)
  artwork/wallpapers/    6 abstract wallpapers, dark + light, 1080p + 4K (JPEG)
  overlay files:         PNG icons, wallpapers, panel icon font, sounds, logo PNGs
  board files:           boot splash images, GRUB theme images
Requirements (host): python3 + numpy + fonttools, rsvg-convert, ImageMagick `convert`.
Third-party inputs are downloaded once into dl/kiwi-artwork/ and verified by SHA-256:
Inter 4.1 (SIL OFL 1.1) and lucide-static 1.86.0 (ISC).
"""
import hashlib
import io
import json
import math
import os
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import wave
import zipfile

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXT = os.path.join(ROOT, "buildroot-external")
OVL = os.path.join(EXT, "overlay")
BOARD = os.path.join(EXT, "board", "kiwios")
ART = os.path.join(ROOT, "artwork")
CACHE = os.path.join(ROOT, "dl", "kiwi-artwork")
T = json.load(open(os.path.join(ROOT, "design", "tokens.json")))
PAL = T["palette"]

INPUTS = {
    "inter": ("https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip",
              "9883fdd4a49d4fb66bd8177ba6625ef9a64aa45899767dde3d36aa425756b11e"),
    "lucide": ("https://registry.npmjs.org/lucide-static/-/lucide-static-1.86.0.tgz", None),
}


def C(name):
    return PAL[name]


def rgbf(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32) / 255.0


def run(*cmd):
    subprocess.run(cmd, check=True)


def fetch(key):
    url, sha = INPUTS[key]
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, os.path.basename(url))
    if not os.path.exists(path):
        print("  downloading", url)
        with urllib.request.urlopen(url) as r, open(path + ".part", "wb") as f:
            shutil.copyfileobj(r, f)
        os.rename(path + ".part", path)
    if sha:
        got = hashlib.sha256(open(path, "rb").read()).hexdigest()
        if got != sha:
            sys.exit(f"checksum mismatch for {path}")
    return path


def write(path, data, mode="w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, mode) as f:
        f.write(data)


# =========================================================================== logo
def inter_font(style):
    from fontTools.ttLib import TTFont
    z = zipfile.ZipFile(fetch("inter"))
    return TTFont(io.BytesIO(z.read(f"extras/ttf/Inter-{style}.ttf")))


def text_path(font, text, tracking=0, x0=0.0):
    """Outline `text` (font units, baseline at y=0, y up) -> (svg path d, advance)."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    kern = {}
    d = []
    x = x0
    prev = None
    for ch in text:
        g = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        gs[g].draw(TransformPen(pen, (1, 0, 0, -1, x, 0)))
        d.append(pen.getCommands())
        x += hmtx[g][0] + tracking
        prev = g
    return " ".join(d), x - tracking


def monogram_svg(size=512, tile=None, glyph="#FFFFFF", radius=0.22):
    """Geometric K: a vertical bar and a detached chevron, in a rounded square.
    Coordinates on a 512 grid; stroke width 50, cap height 240 (136..376)."""
    tile = tile or C("blue-500")
    w, top, bot, mid = 50, 136, 376, 256
    x0 = 144                                  # bar
    gap = 26                                  # space between bar and chevron
    vx = x0 + w + gap                         # chevron vertex (left-most point)
    tx = 372                                  # chevron arms end (right edge)
    ang = math.atan2(mid - top, tx - vx)      # arm angle
    dx = w / math.sin(ang)                    # horizontal thickness of an arm
    bar = f"M{x0},{top}h{w}v{bot - top}h-{w}z"
    chev = (f"M{vx},{mid}L{tx - dx:.1f},{top}H{tx}L{vx + dx:.1f},{mid}"
            f"L{tx},{bot}H{tx - dx:.1f}Z")
    r = radius * 512
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 512 512">
  <title>Kiwi OS</title>
  <rect width="512" height="512" rx="{r:.0f}" fill="{tile}"/>
  <path fill="{glyph}" d="{bar} {chev}"/>
</svg>
"""


def wordmark(color, semibold, medium, height_px=None):
    """'Kiwi OS' wordmark: Kiwi in SemiBold, OS in Medium with open tracking."""
    upm = semibold["head"].unitsPerEm
    d1, adv1 = text_path(semibold, "Kiwi", tracking=-int(upm * 0.01))
    gap = int(upm * 0.30)
    d2, adv2 = text_path(medium, "OS", tracking=int(upm * 0.06), x0=adv1 + gap)
    cap = semibold["OS/2"].sCapHeight
    pad = int(upm * 0.02)
    vb_w = adv2 + pad * 2
    vb_h = cap + pad * 2
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad} {-cap - pad} {vb_w} {vb_h}" '
            f'width="{vb_w / vb_h * 100:.1f}" height="100">\n  <title>Kiwi OS</title>\n'
            f'  <path fill="{color}" d="{d1} {d2}"/>\n</svg>\n'), vb_w, vb_h, (d1 + " " + d2), pad, cap


def make_logo():
    print("logo")
    sb, md = inter_font("SemiBold"), inter_font("Medium")
    out = os.path.join(ART, "logo")
    write(os.path.join(out, "kiwi-monogram.svg"), monogram_svg())
    write(os.path.join(out, "kiwi-monogram-mono-light.svg"), monogram_svg(tile="#FFFFFF", glyph=C("gray-900")))
    write(os.path.join(out, "kiwi-monogram-mono-dark.svg"), monogram_svg(tile=C("gray-900"), glyph="#FFFFFF"))
    for name, col in (("light", C("gray-50")), ("dark", C("gray-900"))):
        svg, w, h, d, pad, cap = wordmark(col, sb, md)
        write(os.path.join(out, f"kiwi-wordmark-{name}.svg"), svg)
        # lockup: monogram (height = 1.6 x cap height) + gap + wordmark
        mh = cap * 1.6
        gap = mh * 0.42
        scale = mh / 512
        tw = mh + gap + w
        lock = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {tw:.0f} {mh:.0f}" '
                f'width="{tw / mh * 100:.1f}" height="100">\n  <title>Kiwi OS</title>\n'
                f'  <g transform="scale({scale:.5f})">{monogram_svg().split(chr(10), 2)[2].rsplit("</svg>", 1)[0]}</g>\n'
                f'  <g transform="translate({mh + gap + pad:.1f} {mh / 2 + cap / 2:.1f})"><path fill="{col}" d="{d}"/></g>\n'
                f'</svg>\n')
        write(os.path.join(out, f"kiwi-lockup-{name}.svg"), lock)
    return sb, md


# ====================================================================== wallpapers
def grain(h, w, amount, seed=7):
    rng = np.random.default_rng(seed)
    return (rng.standard_normal((h, w, 1)).astype(np.float32)) * amount


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a * (1 - t) + b * t


def save_jpeg(img, path, quality=90):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    arr = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w = arr.shape[:2]
    ppm = path + ".ppm"
    with open(ppm, "wb") as f:
        f.write(f"P6 {w} {h} 255\n".encode())
        f.write(arr.tobytes())
    run("convert", ppm, "-sampling-factor", "4:2:0", "-strip", "-quality", str(quality),
        "-interlace", "JPEG", path)
    os.unlink(ppm)


def base_gradient(X, Y, c0, c1, angle=0.6):
    t = np.clip((X * math.cos(angle) + Y * math.sin(angle)) / (math.cos(angle) + math.sin(angle)), 0, 1)
    return mix(c0, c1, t[..., None])


def wp_slate(X, Y, dark):
    c0, c1 = (rgbf(C("gray-850")), rgbf(C("gray-950"))) if dark else (rgbf("#FBFCFD"), rgbf(C("gray-100")))
    img = base_gradient(X, Y, c0, c1)
    glow = np.exp(-(((X - 0.78) / 0.42) ** 2 + ((Y - 0.30) / 0.38) ** 2))
    acc = rgbf(C("blue-500"))
    img = mix(img, acc, (glow * (0.16 if dark else 0.10))[..., None])
    glow2 = np.exp(-(((X - 0.12) / 0.35) ** 2 + ((Y - 0.95) / 0.30) ** 2))
    img = mix(img, rgbf(C("gray-600") if dark else "#FFFFFF"), (glow2 * 0.10)[..., None])
    return img


def field(X, Y):
    f = (np.sin(X * 3.1 + 1.3) * 0.9 + np.sin(Y * 4.2 - 0.4) * 0.7 +
         np.sin((X + Y) * 2.3 + 2.1) * 0.8 + np.sin((X * 1.7 - Y * 2.6) + 0.7) * 0.6)
    f += 1.6 * np.exp(-(((X - 0.66) / 0.22) ** 2 + ((Y - 0.42) / 0.26) ** 2))
    return f


def wp_contour(X, Y, dark, px):
    c0, c1 = (rgbf(C("gray-900")), rgbf(C("gray-950"))) if dark else (rgbf(C("gray-50")), rgbf("#E6E9ED"))
    img = base_gradient(X, Y, c0, c1, 1.1)
    f = field(X * 1.0, Y * 0.5625)
    levels = f * 7.0
    fr = np.abs(levels - np.round(levels))
    gy, gx = np.gradient(levels)
    g = np.sqrt(gx ** 2 + gy ** 2) + 1e-6
    dist = fr / g                      # distance to the nearest contour, in pixels
    line = 1 - smoothstep(0.45 * px, 1.1 * px, dist)
    major = (np.abs(np.round(levels)) % 5 == 0)
    strength = np.where(major, 0.20, 0.10) * (1 if dark else 0.9)
    lc = rgbf(C("gray-300")) if dark else rgbf(C("gray-500"))
    img = mix(img, lc, (line * strength)[..., None])
    return img


def wp_grid(X, Y, dark, px, aspect):
    """Fine dot grid in pixel space (40 px pitch at 1080p), fading out from a soft centre."""
    c0, c1 = (rgbf(C("gray-900")), rgbf("#101216")) if dark else (rgbf("#FAFBFC"), rgbf(C("gray-100")))
    img = base_gradient(X, Y, c0, c1, 0.3)
    scale = px / 1920.0
    pitch, rad = 40.0 * scale, 1.5 * scale
    xs, ys = X * px, Y * px * aspect
    gx = (xs % pitch) - pitch / 2
    gy = (ys % pitch) - pitch / 2
    d = np.sqrt(gx ** 2 + gy ** 2)
    dot = 1 - smoothstep(rad - 0.6, rad + 0.6, d)
    fade = np.exp(-(((X - 0.68) / 0.50) ** 2 + ((Y - 0.50) / 0.55) ** 2))
    dc = rgbf(C("gray-400")) if dark else rgbf(C("gray-400"))
    img = mix(img, dc, (dot * fade * (0.45 if dark else 0.55))[..., None])
    acc = np.exp(-(((X - 0.68) / 0.30) ** 2 + ((Y - 0.50) / 0.30) ** 2))
    img = mix(img, rgbf(C("blue-500")), (acc * (0.06 if dark else 0.04))[..., None])
    return img


def wp_arcs(X, Y, dark, px, aspect):
    c0, c1 = (rgbf(C("gray-850")), rgbf(C("gray-950"))) if dark else (rgbf("#FBFCFD"), rgbf("#E5E8EC"))
    img = base_gradient(X, Y, c0, c1, 2.2)
    cx, cy = 1.08, 1.15
    r = np.sqrt((X - cx) ** 2 + ((Y - cy) * aspect) ** 2)
    n = r / 0.045
    fr = np.abs(n - np.round(n)) * 0.045 * px
    line = 1 - smoothstep(0.5, 1.4, fr)
    fade = smoothstep(1.35, 0.25, r) * smoothstep(0.15, 0.30, r)
    lc = rgbf(C("gray-400")) if dark else rgbf(C("gray-500"))
    img = mix(img, lc, (line * fade * (0.16 if dark else 0.14))[..., None])
    glow = np.exp(-((r - 0.0) / 0.55) ** 2)
    img = mix(img, rgbf(C("blue-500")), (glow * (0.12 if dark else 0.06))[..., None])
    return img


def wp_dune(X, Y, dark):
    top, bottom = (rgbf(C("gray-800")), rgbf(C("gray-950"))) if dark else (rgbf("#FDFDFE"), rgbf(C("gray-150")))
    img = mix(top, bottom, Y[..., None])
    bands = 6
    for i in range(bands):
        t = (i + 1) / (bands + 1)
        yline = 0.25 + 0.75 * t + 0.07 * np.sin(X * (2.1 + i * 0.35) + i * 1.7) * (1 - t * 0.5)
        mask = smoothstep(yline - 0.002, yline + 0.002, Y)
        shade = mix(top, bottom, 0.25 + 0.75 * t)
        shade = mix(shade, rgbf(C("blue-500")), 0.05 * (1 - t) if dark else 0.03 * (1 - t))
        img = mix(img, shade, mask[..., None] * 0.55)
    return img


def wp_prism(X, Y, dark, aspect):
    c0, c1 = (rgbf(C("gray-900")), rgbf(C("gray-950"))) if dark else (rgbf("#FAFBFC"), rgbf(C("gray-100")))
    img = base_gradient(X, Y, c0, c1, 0.9)
    planes = [((0.38, 0.0), (1.0, 0.0), (1.0, 0.62), 0.05),
              ((0.62, 1.0), (1.0, 0.36), (1.0, 1.0), 0.08),
              ((0.0, 1.0), (0.30, 0.58), (0.72, 1.0), 0.04)]
    for (ax, ay), (bx, by), (cx, cy), a in planes:
        def side(px_, py_, qx, qy):
            return (X - px_) * (qy - py_) - (Y - py_) * (qx - px_)
        s1, s2, s3 = side(ax, ay, bx, by), side(bx, by, cx, cy), side(cx, cy, ax, ay)
        inside = ((s1 >= 0) & (s2 >= 0) & (s3 >= 0)) | ((s1 <= 0) & (s2 <= 0) & (s3 <= 0))
        tone = rgbf(C("gray-600") if dark else "#FFFFFF")
        grad = np.clip(1 - Y, 0, 1)
        img = mix(img, tone, (inside * a * (0.6 + 0.4 * grad))[..., None])
    glow = np.exp(-(((X - 0.85) / 0.25) ** 2 + ((Y - 0.2) / 0.25) ** 2))
    img = mix(img, rgbf(C("blue-500")), (glow * (0.10 if dark else 0.05))[..., None])
    return img



# Kiwi OS 2 default wallpaper: layered glass sheets with bright edges
FLOW_WHITE = np.ones(3, np.float32)


def flow_sheet(img,X,Y,aspect,curve,edge,mid,deep,alpha,rim,depthk,sheen):
    c,dc=curve(X)
    n=np.sqrt(1+(dc*aspect)**2)
    d=(Y-c)*aspect/n                 # signed distance to the edge (X units), >0 inside
    aa=1.5/ X.shape[1]
    inside=smoothstep(-aa,aa,d)
    t=1-np.exp(-np.maximum(d,0)/depthk)
    col=np.where((t<0.5)[...,None], mix(edge,mid,(t/0.5)[...,None]), mix(mid,deep,((t-0.5)/0.5)[...,None]))
    img=mix(img,col,(inside*alpha)[...,None])
    r=np.exp(-(d/ (2.2/X.shape[1]*1.0+0.0015))**2)
    img=mix(img,FLOW_WHITE,(r*rim)[...,None])
    glow=np.exp(-(np.maximum(d,0)/0.012))*inside
    img=mix(img,FLOW_WHITE,(glow*sheen)[...,None])
    return img

def flow_curve(y0,a1,f1,p1,a2,f2,p2,tilt):
    def c(X):
        v=y0+tilt*(X-0.5)+a1*np.sin(X*f1+p1)+a2*np.sin(X*f2+p2)
        dv=tilt+a1*f1*np.cos(X*f1+p1)+a2*f2*np.cos(X*f2+p2)
        return v,dv
    return c

def wp_flow_render(w, h, dark):
    ys,xs=np.mgrid[0:h,0:w].astype(np.float32); X=xs/w; Y=ys/h; aspect=h/w
    if dark:
        img=mix(rgbf('#0D1330'),rgbf('#04050B'),smoothstep(-0.2,1.1,Y*0.8+X*0.2)[...,None])
        img=mix(img,rgbf('#22307A'),(np.exp(-(((X-0.80)/0.40)**2+((Y-0.30)/0.35)**2))*0.55)[...,None])
        img=mix(img,rgbf('#3A1A6E'),(np.exp(-(((X-0.10)/0.30)**2+((Y-0.15)/0.30)**2))*0.35)[...,None])
        layers=[
          (flow_curve(0.42,0.10,2.2,3.3,0.03,5.1,1.0,-0.60),'#9E8CFF','#5537C9','#1B1050',0.55,0.30,0.20,0.10),
          (flow_curve(0.58,0.13,2.0,2.4,0.04,4.3,0.3,-0.45),'#7DB7FF','#2F5BDB','#0A1A5C',0.80,0.55,0.16,0.16),
          (flow_curve(0.80,0.09,2.6,0.9,0.03,5.7,2.0,-0.30),'#7FE3FF','#167BD6','#062062',0.92,0.65,0.13,0.20),
        ]
    else:
        img=mix(rgbf('#F7F1E3'),rgbf('#DCE8F7'),smoothstep(0,1,X*0.45+Y*0.75)[...,None])
        img=mix(img,rgbf('#FFFBF2'),(np.exp(-(((X-0.18)/0.40)**2+((Y-0.15)/0.35)**2))*0.7)[...,None])
        layers=[
          (flow_curve(0.42,0.10,2.2,3.3,0.03,5.1,1.0,-0.60),'#E6ECFF','#A9BEF5','#6E8FE6',0.55,0.9,0.20,0.25),
          (flow_curve(0.58,0.13,2.0,2.4,0.04,4.3,0.3,-0.45),'#CFE6FF','#5C98F2','#1D4FC9',0.88,0.95,0.16,0.25),
          (flow_curve(0.80,0.09,2.6,0.9,0.03,5.7,2.0,-0.30),'#C4F0FF','#2E8AEB','#0B3AA8',0.95,0.95,0.13,0.25),
        ]
    for curve,e,m,dp,a,rim,k,sh in layers:
        img=flow_sheet(img,X,Y,aspect,curve,rgbf(e),rgbf(m),rgbf(dp),a,rim,k,sh)
    rng=np.random.default_rng(7)
    img=img+rng.standard_normal((h,w,1)).astype(np.float32)*(0.006 if dark else 0.004)
    return img


WALLPAPERS = ["slate", "contour", "grid", "arcs", "dune", "prism"]


def render_wallpaper(name, dark, w, h):
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    X = xs / w
    Y = ys / h
    aspect = h / w
    px = w                            # pixels per unit X
    if name == "slate":
        img = wp_slate(X, Y, dark)
    elif name == "contour":
        img = wp_contour(X, Y, dark, 1.0)
    elif name == "grid":
        img = wp_grid(X, Y, dark, px, aspect)
    elif name == "arcs":
        img = wp_arcs(X, Y, dark, px, aspect)
    elif name == "dune":
        img = wp_dune(X, Y, dark)
    else:
        img = wp_prism(X, Y, dark, aspect)
    return img + grain(h, w, 0.006 if dark else 0.004)


def make_wallpapers():
    print("wallpapers")
    out_art = os.path.join(ART, "wallpapers")
    out_sys = os.path.join(OVL, "usr/share/backgrounds/kiwi")
    os.makedirs(out_art, exist_ok=True)
    for name in WALLPAPERS:
        for dark in (True, False):
            v = "dark" if dark else "light"
            for w, h, tag in ((1920, 1080, "1080p"), (3840, 2160, "4k")):
                img = render_wallpaper(name, dark, w, h)
                p = os.path.join(out_sys, f"{name}-{v}-{tag}.jpg")
                save_jpeg(img, p, 88 if tag == "4k" else 90)
            # small preview for docs / settings
            prev = os.path.join(out_art, f"{name}-{v}-preview.jpg")
            run("convert", os.path.join(out_sys, f"{name}-{v}-1080p.jpg"), "-resize", "320x180",
                "-strip", "-quality", "85", prev)
    shutil.copy(os.path.join(out_art, "slate-dark-preview.jpg"), os.path.join(out_art, "default-preview.jpg"))
    # Kiwi OS 2 only
    out_full = os.path.join(ROOT, "debian", "overlay", "usr/share/backgrounds/kiwi")
    for dark in (True, False):
        v = "dark" if dark else "light"
        for w, h, tag in ((1920, 1080, "1080p"), (3840, 2160, "4k")):
            save_jpeg(wp_flow_render(w, h, dark), os.path.join(out_full, f"flow-{v}-{tag}.jpg"), 88 if tag == "4k" else 90)
        run("convert", os.path.join(out_full, f"flow-{v}-1080p.jpg"), "-resize", "320x180",
            "-strip", "-quality", "85", os.path.join(out_art, f"flow-{v}-preview.jpg"))


# =========================================================================== icons
LUCIDE_GLYPHS = {
    "kiwi-files": "folder", "kiwi-edit": "file-text", "kiwi-view": "image",
    "kiwi-calc": "calculator", "kiwi-monitor": "activity", "kiwi-settings": "settings",
    "kiwi-terminal": "square-terminal", "kiwi-browser": "globe",
    "kiwi-browser-private": "shield", "kiwi-screenshot": "camera", "kiwi-store": "shopping-bag",
}
# Kiwi OS 2 icon colours: (gradient top, gradient bottom, glyph colour)
ICON_COLOURS = {
    "kiwi-files": ("#6CC7FF", "#1C74F0", "#FFFFFF"),
    "kiwi-edit": ("#FFE58A", "#FFBE2E", "#5C4300"),
    "kiwi-view": ("#4FE0B0", "#0E9C8F", "#FFFFFF"),
    "kiwi-calc": ("#FFB547", "#F26B1D", "#FFFFFF"),
    "kiwi-monitor": ("#3B414C", "#15181D", "#4CE08A"),
    "kiwi-settings": ("#B9C0CB", "#6A7280", "#FFFFFF"),
    "kiwi-terminal": ("#454B57", "#121417", "#FFFFFF"),
    "kiwi-browser": ("#58D2FF", "#1F6BF0", "#FFFFFF"),
    "kiwi-browser-private": ("#A585FF", "#5A35D0", "#FFFFFF"),
    "kiwi-screenshot": ("#FF7AB8", "#B4329E", "#FFFFFF"),
    "kiwi-store": ("#45B6FF", "#1452F0", "#FFFFFF"),
}
PANEL_GLYPHS = ["layout-grid", "wifi", "wifi-off", "ethernet-port", "unplug", "volume-2", "volume-1",
                "volume-x", "volume", "power", "lock", "log-out", "rotate-ccw", "keyboard", "search",
                "chevron-down", "settings", "bell-off", "toggle-right",
                # for plugins' top-bar buttons ("icon" in plugin.json); append only, never reorder
                "sparkles", "bot", "circle-dot", "square", "video", "puzzle", "cloud", "clipboard",
                "music", "timer", "star", "heart", "zap", "terminal", "globe", "calendar",
                "message-circle", "bookmark", "camera", "sun", "moon", "mic", "cpu", "coffee",
                "gauge", "arrow-down-up", "languages", "shield", "shield-check"]


def lucide():
    t = tarfile.open(fetch("lucide"))
    return t


def lucide_svg(t, name):
    return t.extractfile(f"package/icons/{name}.svg").read().decode()


TILE_DEFS = """
    <filter id="drop" x="-20%" y="-20%" width="140%" height="150%">
      <feGaussianBlur stdDeviation="1.3"/>
    </filter>
    <linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.30"/>
      <stop offset="0.48" stop-color="#FFFFFF" stop-opacity="0.07"/>
      <stop offset="0.62" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="rim" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.55"/>
      <stop offset="0.4" stop-color="#FFFFFF" stop-opacity="0.10"/>
      <stop offset="1" stop-color="#000000" stop-opacity="0.18"/>
    </linearGradient>"""


def tile_svg(top, bottom, content, title=""):
    """Kiwi OS 2 app tile: rounded square with a colour gradient, a soft glass
    highlight on the upper half, a light rim and a small drop shadow."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
  <defs>
    <linearGradient id="tile" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{top}"/>
      <stop offset="1" stop-color="{bottom}"/>
    </linearGradient>{TILE_DEFS}
  </defs>
  <rect x="5" y="6.5" width="54" height="54" rx="13" fill="#000000" opacity="0.30" filter="url(#drop)"/>
  <rect x="5" y="5" width="54" height="54" rx="13" fill="url(#tile)"/>
  <rect x="5" y="5" width="54" height="54" rx="13" fill="url(#gloss)"/>
  <rect x="5.5" y="5.5" width="53" height="53" rx="12.5" fill="none" stroke="url(#rim)"/>
{content}
</svg>
"""


def app_icon(glyph_svg, colours=("#5E6570", "#22272D", "#FFFFFF")):
    import re
    inner = re.search(r"<svg[^>]*>(.*)</svg>", glyph_svg, re.S).group(1)
    top, bottom, ink = colours
    glyph = f"""  <g transform="translate(14.6 14.6) scale(1.45)" fill="none" stroke="{ink}" stroke-width="1.75"
     stroke-linecap="round" stroke-linejoin="round">{inner}</g>"""
    return tile_svg(top, bottom, glyph)


def launchpad_icon():
    """3 x 3 grid of colourful rounded squares on a dark glass tile."""
    cols = ["#FF6B6B", "#FFB547", "#FFE066", "#4CE08A", "#4FD1E0", "#5AA9FF",
            "#8B7BFF", "#D57BFF", "#FF7AB8"]
    cells = []
    for i, c in enumerate(cols):
        x = 16.5 + (i % 3) * 11
        y = 16.5 + (i // 3) * 11
        cells.append(f'  <rect x="{x}" y="{y}" width="9" height="9" rx="2.6" fill="{c}"/>')
    return tile_svg("#4A5060", "#1A1D24", "\n".join(cells))


def trash_icon(full=False):
    """A frosted glass bin (not a tile), like a real object on the dock."""
    papers = ""
    if full:
        papers = """  <path d="M20 22 L26 13 L33 17 L30 23 Z" fill="#FFFFFF" stroke="#C8CFD9" stroke-width="0.8"/>
  <path d="M30 21 L37 11 L45 16 L41 23 Z" fill="#F4F6FA" stroke="#C8CFD9" stroke-width="0.8"/>
  <path d="M25 22 Q32 15 40 22 Z" fill="#E7ECF3" stroke="#C8CFD9" stroke-width="0.8"/>"""
    ribs = "".join(f'<path d="M{x} 27 L{x + (x - 32) * 0.08:.2f} 55" stroke="#FFFFFF" stroke-opacity="0.45" stroke-width="1.6" stroke-linecap="round"/>'
                   for x in (22, 27, 32, 37, 42))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
  <defs>
    <linearGradient id="body" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#C9D2DE" stop-opacity="0.85"/>
      <stop offset="0.45" stop-color="#F4F7FB" stop-opacity="0.92"/>
      <stop offset="1" stop-color="#AEB8C6" stop-opacity="0.85"/>
    </linearGradient>
    <linearGradient id="lid" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFFFF"/>
      <stop offset="1" stop-color="#C3CCD8"/>
    </linearGradient>
    <filter id="drop" x="-20%" y="-20%" width="140%" height="150%"><feGaussianBlur stdDeviation="1.3"/></filter>
  </defs>
  <ellipse cx="32" cy="58" rx="15" ry="2.6" fill="#000000" opacity="0.28" filter="url(#drop)"/>
{papers}
  <path d="M15.5 24 L48.5 24 L45 56 Q44.7 58 42.6 58 L21.4 58 Q19.3 58 19 56 Z" fill="url(#body)" stroke="#8C97A6" stroke-width="0.9"/>
  {ribs}
  <rect x="13" y="21" width="38" height="5" rx="2.5" fill="url(#lid)" stroke="#8C97A6" stroke-width="0.9"/>
</svg>
"""


def make_icons(t):
    print("icons")
    out = os.path.join(ART, "icons")
    os.makedirs(out, exist_ok=True)
    for name, glyph in LUCIDE_GLYPHS.items():
        svg = lucide_svg(t, glyph)
        # strip lucide's own attributes, keep children
        write(os.path.join(out, f"{name}.svg"), app_icon(svg, ICON_COLOURS[name]))
    write(os.path.join(out, "kiwi-logo.svg"), monogram_svg(64))
    write(os.path.join(out, "kiwi-launchpad.svg"), launchpad_icon())
    write(os.path.join(out, "kiwi-trash.svg"), trash_icon(False))
    write(os.path.join(out, "kiwi-trash-full.svg"), trash_icon(True))
    icons = os.path.join(EXT, "package/kiwi-apps/src/icons")
    shutil.rmtree(icons, ignore_errors=True)
    os.makedirs(os.path.join(icons, "scalable"))
    for f in sorted(os.listdir(out)):
        shutil.copy(os.path.join(out, f), os.path.join(icons, "scalable", f))
        for size in (16, 22, 24, 32, 48, 64, 128, 256):
            d = os.path.join(icons, f"{size}x{size}")
            os.makedirs(d, exist_ok=True)
            run("rsvg-convert", "-w", str(size), "-h", str(size), os.path.join(out, f),
                "-o", os.path.join(d, f[:-4] + ".png"))


def make_icon_font(t):
    print("panel icon font")
    from fontTools import subset
    from fontTools.ttLib import TTFont
    codepoints = json.loads(t.extractfile("package/font/codepoints.json").read())
    font = TTFont(io.BytesIO(t.extractfile("package/font/lucide.ttf").read()), lazy=True)
    for tag in ("GSUB", "GPOS"):        # ligature tables are not needed (and fail to parse)
        if tag in font:
            del font[tag]
    cps = [codepoints[n] for n in PANEL_GLYPHS]
    opts = subset.Options()
    opts.name_IDs = ["*"]
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=cps)
    sub.subset(font)
    # Re-map the glyphs to Supplementary Private Use Area-A (U+F0000...), which
    # Inter and DejaVu do not use (Inter has glyphs in the BMP private use area).
    from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
    old = font.getBestCmap()
    new_map, glyph_cp = {}, {}
    for i, n in enumerate(PANEL_GLYPHS):
        cp = 0xF0000 + i
        new_map[cp] = old[codepoints[n]]
        glyph_cp[n] = cp
    cmap = font["cmap"]
    tables = []
    for fmt, pid, eid in ((12, 3, 10), (12, 0, 4)):
        st = CmapSubtable.newSubtable(fmt)
        st.platformID, st.platEncID, st.language = pid, eid, 0
        st.cmap = dict(new_map)
        tables.append(st)
    cmap.tables = tables
    for rec in font["name"].names:
        if rec.nameID in (1, 4, 16):
            rec.string = "Kiwi Icons"
        elif rec.nameID == 6:
            rec.string = "KiwiIcons"
    out = os.path.join(OVL, "usr/share/fonts/kiwi-icons/KiwiIcons.ttf")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    font.save(out)
    # codepoint table for the panel config / scripts
    table = "\n".join(f"KIWI_ICON_{n.upper().replace('-', '_')}='{chr(glyph_cp[n])}'" for n in PANEL_GLYPHS)
    write(os.path.join(OVL, "usr/share/kiwi/theme/icons.sh"),
          "# Panel icon glyphs (Kiwi Icons font, from Lucide, ISC). Generated by scripts/gen-artwork.py\n" + table + "\n")
    lic = t.extractfile("package/LICENSE").read().decode()
    write(os.path.join(OVL, "usr/share/fonts/kiwi-icons/LICENSE"), lic)
    return {n: chr(glyph_cp[n]) for n in PANEL_GLYPHS}


# ========================================================================== sounds
def synth(path, parts, rate=22050, gain=0.35):
    total = max(start + dur for start, dur, *_ in parts)
    n = int(total * rate)
    out = np.zeros(n, dtype=np.float32)
    t_all = np.arange(n) / rate
    for start, dur, freq, amp, attack in parts:
        i0, i1 = int(start * rate), int((start + dur) * rate)
        t = t_all[i0:i1] - start
        env = np.minimum(1, t / attack) * np.exp(-t * 4.5 / dur)
        tone = (np.sin(2 * np.pi * freq * t) + 0.18 * np.sin(2 * np.pi * freq * 2 * t)
                + 0.05 * np.sin(2 * np.pi * freq * 3 * t))
        out[i0:i1] += amp * env * tone
    fade = int(0.01 * rate)
    out[-fade:] *= np.linspace(1, 0, fade)
    out = out / max(1e-6, np.abs(out).max()) * gain
    data = (out * 32767).astype("<i2").tobytes()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(data)


def make_sounds():
    print("sounds")
    d = os.path.join(OVL, "usr/share/sounds/kiwi")
    # startup: a soft rising fifth (E5 -> B5) over a low pad, 1.2 s
    synth(os.path.join(d, "startup.wav"), [
        (0.00, 1.20, 329.63, 0.35, 0.08), (0.00, 1.20, 493.88, 0.20, 0.10),
        (0.12, 1.05, 659.25, 0.55, 0.02), (0.30, 0.90, 987.77, 0.45, 0.02)])
    # login: single soft chime, 0.45 s
    synth(os.path.join(d, "login.wav"), [(0.0, 0.45, 880.0, 0.6, 0.01), (0.0, 0.45, 1318.5, 0.25, 0.01)], gain=0.28)
    # alert: two short low tones, 0.35 s
    synth(os.path.join(d, "alert.wav"), [(0.0, 0.14, 392.0, 0.7, 0.005), (0.17, 0.16, 329.63, 0.7, 0.005)], gain=0.32)
    # volume: short tick, 60 ms
    synth(os.path.join(d, "volume.wav"), [(0.0, 0.06, 1046.5, 0.8, 0.002)], gain=0.25)


# ====================================================================== boot images
def svg_to_png(svg_path, png, w=None, h=None, bg=None):
    cmd = ["rsvg-convert"]
    if w:
        cmd += ["-w", str(w)]
    if h:
        cmd += ["-h", str(h)]
    if bg:
        cmd += ["-b", bg]
    run(*cmd, svg_path, "-o", png)


def make_boot_images():
    print("boot images")
    logo = os.path.join(ART, "logo")
    tmp = os.path.join(CACHE, "tmp")
    os.makedirs(tmp, exist_ok=True)
    # Boot splash: lockup centred on the splash background (opaque)
    bg = C("gray-950")
    svg_to_png(os.path.join(logo, "kiwi-lockup-light.svg"), os.path.join(tmp, "lockup.png"), h=56)
    run("convert", "-size", "420x140", f"xc:{bg}", os.path.join(tmp, "lockup.png"),
        "-gravity", "center", "-composite", "-strip", os.path.join(BOARD, "splash.png"))
    # psplash progress bar frame: 4 px border in the background colour -> 2 px line
    run("convert", "-size", "168x10", f"xc:{bg}", "-strip", os.path.join(BOARD, "splash-bar.png"))
    # GRUB theme images
    g = os.path.join(BOARD, "grub/themes/kiwi")
    for f in os.listdir(g):
        if f.endswith(".png"):
            os.unlink(os.path.join(g, f))
    svg_to_png(os.path.join(logo, "kiwi-lockup-light.svg"), os.path.join(g, "logo.png"), h=44)
    # GRUB only reads RGB(A) PNGs: force 32-bit output (ImageMagick writes
    # single-colour images as palette PNGs otherwise).
    run("convert", "-size", "8x8", f"xc:{C('gray-700')}", "PNG32:" + os.path.join(g, "select_c.png"))
    run("convert", "-size", "8x8", f"xc:{C('gray-900')}", "PNG32:" + os.path.join(g, "terminal_c.png"))
    # system logo PNGs (about pages, greeter)
    k = os.path.join(OVL, "usr/share/kiwi")
    for f in ("kiwi-lockup-light.svg", "kiwi-lockup-dark.svg", "kiwi-monogram.svg"):
        shutil.copy(os.path.join(logo, f), os.path.join(k, f))
    for h in (32, 48):
        svg_to_png(os.path.join(logo, "kiwi-lockup-light.svg"), os.path.join(k, f"kiwi-lockup-light-{h}.png"), h=h)
        svg_to_png(os.path.join(logo, "kiwi-lockup-dark.svg"), os.path.join(k, f"kiwi-lockup-dark-{h}.png"), h=h)
    for s in (64, 128):
        svg_to_png(os.path.join(logo, "kiwi-monogram.svg"), os.path.join(k, f"kiwi-monogram-{s}.png"), w=s, h=s)
    # Kiwi OS 2 top bar: the K alone, white (dark style) or near-black (light style)
    full = os.path.join(ROOT, "debian", "overlay", "usr/share/kiwi")
    for name, col in (("light", "#FFFFFF"), ("dark", "#16181C")):
        svg = os.path.join(CACHE, "tmp", f"kiwi-mark-{name}.svg")
        write(svg, monogram_svg(64, tile="none", glyph=col).replace('viewBox="0 0 512 512"', 'viewBox="120 120 272 272"'))
        svg_to_png(svg, os.path.join(full, f"kiwi-mark-{name}-32.png"), w=32, h=32)


def main():
    which = set(sys.argv[1:]) or {"logo", "icons", "wallpapers", "sounds", "boot"}
    if "logo" in which:
        make_logo()
    if "icons" in which:
        t = lucide()
        make_icons(t)
        make_icon_font(t)
    if "wallpapers" in which:
        make_wallpapers()
    if "sounds" in which:
        make_sounds()
    if "boot" in which:
        make_boot_images()
    pngs = []
    for base in (os.path.join(EXT, "package/kiwi-apps/src/icons"), os.path.join(OVL, "usr/share/kiwi"),
                 BOARD):
        for dp, _dn, fn in os.walk(base):
            # GRUB needs RGBA PNGs: keep optipng away from the GRUB theme
            if "grub" in dp:
                continue
            pngs += [os.path.join(dp, f) for f in fn if f.endswith(".png")]
    if shutil.which("optipng") and pngs:
        subprocess.run(["optipng", "-quiet", "-o2", *pngs], check=False)
    print("done")


if __name__ == "__main__":
    main()
