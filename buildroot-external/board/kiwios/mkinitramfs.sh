#!/usr/bin/env bash
#
# Build the tiny Kiwi OS live initramfs from the target's BusyBox.
# Usage: mkinitramfs.sh <target-dir> <output.img> <build-id>
#
set -euo pipefail
TARGET="${1:?target dir}"
OUT="${2:?output file}"
ID="${3:?build id}"
HERE="$(cd "$(dirname "$0")" && pwd)"

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

mkdir -p "$WORK"/{bin,sbin,dev,proc,sys,run,newroot,etc,lib,usr}
ln -s lib "$WORK/lib64"
ln -s ../bin "$WORK/usr/bin"
ln -s ../sbin "$WORK/usr/sbin"
ln -s ../lib "$WORK/usr/lib"

install -m 0755 "$TARGET/bin/busybox" "$WORK/bin/busybox"

# Copy the shared libraries BusyBox needs (recursively) + the ELF interpreter.
find_lib() {
	local d
	for d in "$TARGET/lib" "$TARGET/usr/lib" "$TARGET/lib64" "$TARGET/usr/lib64"; do
		[ -e "$d/$1" ] && { echo "$d/$1"; return 0; }
	done
	return 1
}
copy_deps() {
	local lib src
	for lib in $(readelf -d "$1" | sed -n 's/.*(NEEDED).*\[\(.*\)\]/\1/p'); do
		[ -e "$WORK/lib/$lib" ] && continue
		src=$(find_lib "$lib") || { echo "mkinitramfs: missing $lib" >&2; exit 1; }
		cp -L "$src" "$WORK/lib/$lib"
		copy_deps "$WORK/lib/$lib"
	done
}
copy_deps "$WORK/bin/busybox"
interp=$(readelf -l "$WORK/bin/busybox" | sed -n 's/.*interpreter: \(.*\)\]/\1/p')
if [ -n "$interp" ]; then
	cp -L "$TARGET$interp" "$WORK/lib/$(basename "$interp")"
fi

# BusyBox applets used by /init
for a in sh ash cat cp echo grep sed awk mkdir mount umount sleep stat ls \
         switch_root setsid losetup rm touch dmesg blkid ps kill; do
	ln -s busybox "$WORK/bin/$a"
done
ln -s ../bin/busybox "$WORK/sbin/switch_root"

install -m 0755 "$HERE/initramfs/init" "$WORK/init"
echo "$ID" > "$WORK/etc/kiwios.id"

# Reproducible cpio: sorted, fixed owner and timestamps.
find "$WORK" -exec touch -h -d "@${SOURCE_DATE_EPOCH:-0}" {} +
( cd "$WORK" && find . -mindepth 1 | LC_ALL=C sort | \
	cpio --quiet -o -H newc -R 0:0 --reproducible ) | gzip -9n > "$OUT"
echo "mkinitramfs: $OUT ($(du -h "$OUT" | cut -f1))"
