#!/usr/bin/env bash
#
# Kiwi OS post-build script: branding and size trimming of the target rootfs.
# Called by Buildroot with $1 = TARGET_DIR (env: HOST_DIR, BR2_EXTERNAL_KIWIOS_PATH...)
#
set -euo pipefail
TARGET="$1"
TOP="$(cd "${BR2_EXTERNAL_KIWIOS_PATH}/.." && pwd)"
VERSION="${KIWIOS_VERSION:-$(cat "$TOP/VERSION")}"
VERSION="${VERSION#v}"
CODENAME="Hayward"

echo ">>> Kiwi OS post-build (version $VERSION)"

# --------------------------------------------------------------- identity
mkdir -p "$TARGET/etc/kiwi"
echo "$VERSION" > "$TARGET/etc/kiwi/version"
cat > "$TARGET/usr/lib/os-release" <<EOF
NAME="Kiwi OS"
ID=kiwios
VERSION="$VERSION ($CODENAME)"
VERSION_ID=$VERSION
VERSION_CODENAME=$(echo "$CODENAME" | tr 'A-Z' 'a-z')
PRETTY_NAME="Kiwi OS $VERSION"
ANSI_COLOR="1;38;2;142;224;0"
HOME_URL="https://github.com/PlumedeParis/KiwiOS"
BUG_REPORT_URL="https://github.com/PlumedeParis/KiwiOS/issues"
LOGO=kiwi-logo
EOF
ln -sf ../usr/lib/os-release "$TARGET/etc/os-release"
printf '\n  \033[1;38;2;111;155;255mKiwi OS %s\033[0m  (\\l)\n  Log in as "kiwi" (password: kiwi). The desktop runs on tty1 (Ctrl+Alt+F1).\n\n' \
	"$VERSION" > "$TARGET/etc/issue"
echo kiwi > "$TARGET/etc/hostname"
grep -q "kiwi" "$TARGET/etc/hosts" || echo "127.0.1.1	kiwi" >> "$TARGET/etc/hosts"

# sudoers drop-in must be 0440 (device_table.txt also enforces it)
chmod 0440 "$TARGET/etc/sudoers.d/kiwi" 2>/dev/null || true

# --------------------------------------------------------------- desktop entries
rm -f "$TARGET"/usr/share/applications/{footclient,foot-server,htop}.desktop

# --------------------------------------------------------------- size trimming
rm -rf "$TARGET"/usr/share/{doc,man,info,gtk-doc,devhelp,bash-completion,zsh,fish,vala,gir-1.0,aclocal,gettext,installed-tests}
rm -rf "$TARGET"/usr/lib/{cmake,pkgconfig} "$TARGET"/usr/share/pkgconfig
rm -rf "$TARGET"/usr/share/gtk-3.0/demo "$TARGET"/usr/bin/gtk3-{demo,demo-application,widget-factory,icon-browser}

# Python: drop test suites, IDLE, tkinter, docs, ensurepip
for py in "$TARGET"/usr/lib/python3.*; do
	[ -d "$py" ] || continue
	rm -rf "$py"/{test,idlelib,tkinter,turtledemo,ensurepip,pydoc_data,lib2to3,unittest/test,sqlite3/test}
	find "$py" -type d -name tests -prune -exec rm -rf {} +
done

# DejaVu is only a fallback for glyphs Inter lacks: keep DejaVu Sans (+ Bold)
if [ -d "$TARGET/usr/share/fonts/dejavu" ]; then
	find "$TARGET/usr/share/fonts/dejavu" -name '*.ttf' \
		! -name DejaVuSans.ttf ! -name DejaVuSans-Bold.ttf -delete
fi

# Services Kiwi OS does not need
rm -f "$TARGET/etc/init.d/S50crond"
rm -rf "$TARGET"/var/cache/fontconfig/*

# Adwaita: drop the large bitmap sizes (scalable/symbolic + small sizes remain)
ADW="$TARGET/usr/share/icons/Adwaita"
if [ -d "$ADW" ]; then
	rm -rf "$ADW"/{64x64,96x96,256x256,512x512}
	for gtkcache in "$HOST_DIR/bin/gtk-update-icon-cache" "$(command -v gtk-update-icon-cache || true)"; do
		if [ -x "$gtkcache" ]; then
			"$gtkcache" -f -q -t "$ADW" || true
			"$gtkcache" -f -q -t "$TARGET/usr/share/icons/hicolor" || true
			break
		fi
	done
fi

# Console keymaps: keep only common layouts (i386/{qwerty,azerty,qwertz,dvorak,bepo,fgGIod})
if [ -d "$TARGET/usr/share/keymaps" ]; then
	rm -rf "$TARGET"/usr/share/keymaps/{amiga,atari,mac,sun,ppc}
fi

# Static libraries / libtool archives / headers that slipped through
find "$TARGET" \( -name '*.a' -o -name '*.la' \) -type f -delete
rm -rf "$TARGET/usr/include"

echo ">>> post-build done"
