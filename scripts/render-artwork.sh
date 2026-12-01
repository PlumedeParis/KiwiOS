#!/usr/bin/env bash
# Render the SVG artwork in artwork/ to the PNG files used by the build.
# Requires rsvg-convert (Debian/Ubuntu: librsvg2-bin) and the DejaVu fonts.
# The rendered PNGs are committed, so this is only needed after editing SVGs.
set -euo pipefail
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
cd "$(dirname "$0")/.."
A=artwork
B=buildroot-external
command -v rsvg-convert >/dev/null || { echo "rsvg-convert not found (apt install librsvg2-bin)"; exit 1; }

rsvg-convert -w 1920 -h 1080 "$A/wallpaper.svg"       -o "$B/overlay/usr/share/kiwi/wallpaper.png"
rsvg-convert -w 1920 -h 1080 "$A/grub-background.svg" -o "$B/board/kiwios/grub/themes/kiwi/background.png"
rsvg-convert -w 480  -h 360  "$A/splash.svg"          -o "$B/board/kiwios/splash.png"
rsvg-convert -w 128  -h 128  "$A/kiwi-logo.svg"       -o "$B/overlay/usr/share/kiwi/kiwi-logo-128.png"
cp "$A/kiwi-logo.svg" "$B/overlay/usr/share/kiwi/kiwi-logo.svg"

# App icons, installed by the kiwi-apps package into the hicolor theme:
# SVG (for fuzzel's built-in renderer) + PNG sizes (GTK/Waybar/labwc, which
# have no SVG loader on Kiwi OS).
ICONS="$B/package/kiwi-apps/src/icons"
mkdir -p "$ICONS/scalable"
cp "$A"/icons/*.svg "$ICONS/scalable/"
for size in 16 22 24 32 48 64 128; do
    mkdir -p "$ICONS/${size}x${size}"
    for svg in "$A"/icons/*.svg; do
        rsvg-convert -w "$size" -h "$size" "$svg" -o "$ICONS/${size}x${size}/$(basename "${svg%.svg}").png"
    done
done

# GRUB theme widgets: selected-item highlight (9-slice, single image used as center)
python3 - "$TMP" <<'PY'
import sys, os
d = sys.argv[1]
svg = lambda w, h, body: f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">{body}</svg>'
files = {
    "select_c.svg": svg(8, 8, '<rect width="8" height="8" fill="#8EE000"/>'),
    "menu_c.svg":   svg(8, 8, '<rect width="8" height="8" fill="#1b1d1e" fill-opacity="0.85"/>'),
}
for name, data in files.items():
    open(os.path.join(d, name), "w").write(data)
PY
for n in select_c menu_c; do
    rsvg-convert -w 8 -h 8 "$TMP/$n.svg" -o "$B/board/kiwios/grub/themes/kiwi/$n.png"
done

# optimise PNG size if optipng is available
if command -v optipng >/dev/null; then
    optipng -quiet -o2 "$B/overlay/usr/share/kiwi/"*.png "$B/board/kiwios/splash.png" \
        "$B/board/kiwios/grub/themes/kiwi/"*.png "$ICONS"/*/*.png
fi
echo "Artwork rendered."
