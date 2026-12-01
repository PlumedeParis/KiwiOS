#!/usr/bin/env bash
#
# Kiwi OS post-image script: build the initramfs and the hybrid BIOS/UEFI ISO.
# Called by Buildroot with $1 = BINARIES_DIR.
#
#   kiwios.iso
#   ├── boot/grub/grub.cfg, themes/kiwi/   (GRUB menu + theme)
#   └── kiwios/
#       ├── vmlinuz            Linux kernel
#       ├── initrd.img         tiny BusyBox initramfs (finds the medium, sets up overlayfs)
#       ├── rootfs.squashfs    the whole system (zstd)
#       └── kiwios.id          build ID, used to find the right boot medium
#
set -euo pipefail
BIN="$1"
BOARD="${BR2_EXTERNAL_KIWIOS_PATH}/board/kiwios"
VERSION="$(cat "$TARGET_DIR/etc/kiwi/version")"
export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-$(git -C "$BR2_EXTERNAL_KIWIOS_PATH" log -1 --format=%ct 2>/dev/null || date +%s)}"
STAMP="$(date -u -d "@$SOURCE_DATE_EPOCH" +%Y%m%d%H%M%S)"
BUILD_ID="kiwios-${VERSION}-${STAMP}"
ISO="$BIN/kiwios.iso"
STAGE="$BIN/iso-root"

echo ">>> Kiwi OS post-image: $BUILD_ID"

# 1. initramfs -------------------------------------------------------------
"$BOARD/mkinitramfs.sh" "$TARGET_DIR" "$BIN/initrd.img" "$BUILD_ID"

# 2. ISO tree ----------------------------------------------------------------
rm -rf "${STAGE:?}"
mkdir -p "$STAGE/kiwios" "$STAGE/boot/grub/themes/kiwi"
cp "$BIN/bzImage"          "$STAGE/kiwios/vmlinuz"
cp "$BIN/initrd.img"       "$STAGE/kiwios/initrd.img"
cp "$BIN/rootfs.squashfs"  "$STAGE/kiwios/rootfs.squashfs"
echo "$BUILD_ID" >         "$STAGE/kiwios/kiwios.id"

sed "s/@VERSION@/$VERSION/g" "$BOARD/grub/grub.cfg" > "$STAGE/boot/grub/grub.cfg"
for f in "$BOARD"/grub/themes/kiwi/*; do
	sed_target="$STAGE/boot/grub/themes/kiwi/$(basename "$f")"
	case "$f" in
		*.txt) sed "s/@VERSION@/$VERSION/g" "$f" > "$sed_target" ;;
		*)     cp "$f" "$sed_target" ;;
	esac
done

# GRUB fonts (Latin, punctuation, arrows, box drawing) from the target's DejaVu
FONTDIR="$TARGET_DIR/usr/share/fonts/dejavu"
RANGE="0x20-0x7E,0xA0-0x17F,0x2010-0x206F,0x2190-0x21FF,0x2500-0x259F,0x25A0-0x25FF"
grub-mkfont -s 16 -r "$RANGE" -o "$STAGE/boot/grub/themes/kiwi/dejavu_sans_16.pf2" "$FONTDIR/DejaVuSans.ttf"
grub-mkfont -s 12 -r "$RANGE" -o "$STAGE/boot/grub/themes/kiwi/dejavu_sans_12.pf2" "$FONTDIR/DejaVuSans.ttf"
grub-mkfont -s 16 -r "$RANGE" -o "$STAGE/boot/grub/themes/kiwi/dejavu_sans_bold_16.pf2" "$FONTDIR/DejaVuSans-Bold.ttf"

# 3. Hybrid ISO (BIOS El Torito + UEFI El Torito + isohybrid MBR/GPT) --------
rm -f "$ISO"
find "$STAGE" -exec touch -h -d "@$SOURCE_DATE_EPOCH" {} +
grub-mkrescue \
	--compress=xz \
	--fonts="" --locales="" --themes="" \
	--product-name="Kiwi OS" --product-version="$VERSION" \
	-o "$ISO" "$STAGE" \
	-- -volid "KIWIOS" -volset "$BUILD_ID" 2>&1 | grep -v '^xorriso : UPDATE' || true

[ -s "$ISO" ] || { echo "ERROR: ISO was not created" >&2; exit 1; }

size_mb=$(( $(stat -c %s "$ISO") / 1024 / 1024 ))
echo ">>> $ISO: ${size_mb} MiB"
if [ "$size_mb" -ge 1024 ]; then
	echo "ERROR: ISO exceeds the 1 GiB hard limit" >&2
	exit 1
elif [ "$size_mb" -ge 300 ]; then
	echo "WARNING: ISO is larger than the 300 MiB target" >&2
fi
