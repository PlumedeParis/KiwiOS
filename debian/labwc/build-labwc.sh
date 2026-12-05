#!/bin/bash
#
# Kiwi OS 2 - window animations. Rebuilds Debian's labwc (the window manager) with
# animation.c and kiwi-window-animations.patch, then puts the new program in place
# of /usr/bin/labwc (Debian's own is kept as /usr/bin/labwc.debian with dpkg-divert,
# so updates of the labwc package never overwrite it). Runs inside the image
# (chroot), from customize.sh, after the labwc package is installed.
#
# labwc: https://github.com/labwc/labwc (GPL-2.0-only). The changed source is this
# folder plus labwc 0.8.3 from https://deb.debian.org/debian/pool/main/l/labwc/
#
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
VER=0.8.3
URL="https://deb.debian.org/debian/pool/main/l/labwc/labwc_$VER.orig.tar.gz"
SHA256=746be2ff2d0c0c0b795c97fa24c7058f75586685c88a1194c243b6a846f938a5
WORK=/tmp/kiwi-labwc-build

# build tools and headers, removed again at the end
DEPS="gcc patch gettext meson ninja-build pkgconf wayland-protocols libwlroots-0.18-dev libcairo2-dev
libdrm-dev libglib2.0-dev libinput-dev libpango1.0-dev libpng-dev librsvg2-dev
libsfdo-dev libxkbcommon-dev libxml2-dev libxcb1-dev libxcb-ewmh-dev libxcb-icccm4-dev"

installed="$(dpkg-query -W -f '${binary:Package}\n' | sort)"
# shellcheck disable=SC2086
apt-get -q -y install --no-install-recommends $DEPS

mkdir -p "$WORK"
cd "$WORK"
apt-get -q -y install --no-install-recommends curl ca-certificates >/dev/null
curl -fsSL --retry 5 -o labwc.tar.gz "$URL"
echo "$SHA256  labwc.tar.gz" | sha256sum -c --quiet
tar xzf labwc.tar.gz
cd "labwc-$VER"
cp "$HERE/animation.c" src/
cp "$HERE/animation.h" include/
patch -p1 --forward < "$HERE/kiwi-window-animations.patch"

# same features as Debian's build; release mode with Debian's hardening flags
CFLAGS="-O2 -g0 -fstack-protector-strong -fstack-clash-protection -fcf-protection -D_FORTIFY_SOURCE=2" \
LDFLAGS="-Wl,-z,relro -Wl,-z,now -Wl,--as-needed" \
	meson setup build --buildtype=release -Dman-pages=disabled -Dxwayland=enabled \
	-Dsvg=enabled -Dicon=enabled -Dnls=enabled
ninja -C build
strip build/labwc
build/labwc --version

if [ ! -e /usr/bin/labwc.debian ]; then
	dpkg-divert --quiet --local --rename --divert /usr/bin/labwc.debian --add /usr/bin/labwc
fi
install -m755 build/labwc /usr/bin/labwc

# remove the build tools again (only what this script added)
cd /
rm -rf "$WORK"
added="$(comm -13 <(echo "$installed") <(dpkg-query -W -f '${binary:Package}\n' | sort))"
if [ -n "$added" ]; then
	# shellcheck disable=SC2086
	apt-get -q -y purge $added >/dev/null
fi
/usr/bin/labwc --version
