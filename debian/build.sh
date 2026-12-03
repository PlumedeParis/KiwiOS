#!/usr/bin/env bash
#
# Kiwi OS 2 - build the installer ISO from Debian 13 (trixie).
#
#   debian/build.sh base     bootstrap the Debian base system (cached in $WORK/base.tar)
#   debian/build.sh iso      base + Kiwi OS customisation -> out/kiwios-full.iso
#   debian/build.sh all      both (default)
#   debian/build.sh repack   only rebuild the ISO from build-debian/iso (boot menu changes)
#
# Needs root, mmdebstrap, squashfs-tools, xorriso, grub-pc-bin, grub-efi-amd64-bin, mtools.
#
set -euo pipefail
TOP="$(cd "$(dirname "$0")/.." && pwd)"
HERE="$TOP/debian"
WORK="${KIWI_WORK:-$TOP/build-debian}"
OUT="${KIWI_OUT:-$TOP/out}"
VERSION="$(cat "$TOP/VERSION")"
SUITE=trixie
MIRROR="${KIWI_MIRROR:-https://deb.debian.org/debian}"
SECURITY="${KIWI_SECURITY_MIRROR:-https://security.debian.org/debian-security}"
COMPONENTS="main contrib non-free-firmware"
BASE="$WORK/base.tar"
ROOT="$WORK/rootfs"
ISO_DIR="$WORK/iso"
ISO="$OUT/kiwios-full.iso"
export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-$(git -C "$TOP" log -1 --format=%ct 2>/dev/null || date +%s)}"

[ "$(id -u)" = 0 ] || { echo "debian/build.sh must run as root" >&2; exit 1; }
mkdir -p "$WORK" "$OUT"

# Build machines behind an HTTPS proxy with its own CA (CI runners have none).
APT_PROXY_OPTS=()
PROXY_CA=
if [ -n "${HTTPS_PROXY:-${https_proxy:-}}" ]; then
	APT_PROXY_OPTS+=(--aptopt="Acquire::https::Proxy \"${HTTPS_PROXY:-$https_proxy}\"")
	for ca in "${SSL_CERT_FILE:-}" /root/.ccr/ca-bundle.crt; do
		[ -n "$ca" ] && [ -r "$ca" ] && { PROXY_CA="$ca"; break; }
	done
	if [ -n "$PROXY_CA" ]; then
		# same path on the host (mmdebstrap's apt) and in the chroot (hooks)
		cp "$PROXY_CA" /etc/kiwi-build-ca.crt
		APT_PROXY_OPTS+=(--aptopt="Acquire::https::CAInfo \"/etc/kiwi-build-ca.crt\"")
	fi
fi

log() { printf '\n\033[1m>>> %s\033[0m\n' "$*"; }

packages() {
	sed -e 's/#.*//' -e 's/[[:space:]]//g' "$HERE/packages.list" | grep -v '^$' | paste -sd, -
}

# Debian's archive keys, pinned: hosts such as Ubuntu ship an older keyring
# that does not know the trixie keys.
KEYRING_DEB="pool/main/d/debian-archive-keyring/debian-archive-keyring_2025.1_all.deb"
KEYRING_SHA256="9ea7778e443144ca490668737a8ab22dd3e748bb99e805e22ec055abeb3c7fac"
keyring() {
	local dir="$WORK/keyring"
	if [ ! -s "$dir/keyring.ok" ]; then
		rm -rf "$dir"; mkdir -p "$dir"
		curl -fsSL --retry 3 -o "$dir/k.deb" "$MIRROR/$KEYRING_DEB"
		echo "$KEYRING_SHA256  $dir/k.deb" | sha256sum -c - >/dev/null
		dpkg-deb -x "$dir/k.deb" "$dir/x"
		echo ok > "$dir/keyring.ok"
	fi
	# apt checks signatures as the unprivileged _apt user: the keys must be in a
	# folder everyone can read (CI runners keep the work folder in a private home)
	local pub=/tmp/kiwi-build-keyrings
	rm -rf "$pub"
	install -d -m 0755 "$pub"
	cp -L "$dir"/x/usr/share/keyrings/*.gpg "$pub/"
	chmod 0644 "$pub"/*
	echo "$pub"
}

# --------------------------------------------------------------------------- base
build_base() {
	if [ -s "$BASE" ] && [ "$BASE" -nt "$HERE/packages.list" ] && [ "$BASE" -nt "$HERE/build.sh" ]; then
		log "Debian base is up to date ($BASE)"
		return
	fi
	log "Bootstrapping Debian $SUITE"
	local ca_hook=()
	[ -n "$PROXY_CA" ] && ca_hook=(--setup-hook="cp '$PROXY_CA' \"\$1/etc/kiwi-build-ca.crt\"")
	rm -f "$BASE.tmp"
	local keys
	keys="$(keyring)"
	mmdebstrap --mode=root --variant=apt --format=tar \
		--keyring="$keys" \
		--components="$COMPONENTS" \
		--aptopt='APT::Install-Recommends "true"' \
		--aptopt='Acquire::Retries "5"' \
		"${APT_PROXY_OPTS[@]}" \
		"${ca_hook[@]}" \
		--include="$(packages)" \
		"$SUITE" "$BASE.tmp" \
		"deb $MIRROR $SUITE $COMPONENTS" \
		"deb $MIRROR $SUITE-updates $COMPONENTS" \
		"deb $SECURITY $SUITE-security $COMPONENTS"
	mv "$BASE.tmp" "$BASE"
	log "Base: $(du -h "$BASE" | cut -f1)"
}

# --------------------------------------------------------------------------- chroot helpers
MOUNTS=()
mount_chroot() {
	for d in proc sys dev dev/pts run; do
		mkdir -p "$ROOT/$d"
	done
	mount -t proc proc "$ROOT/proc";            MOUNTS+=("$ROOT/proc")
	mount -t sysfs sys "$ROOT/sys";             MOUNTS+=("$ROOT/sys")
	mount --bind /dev "$ROOT/dev";              MOUNTS+=("$ROOT/dev")
	mount --bind /dev/pts "$ROOT/dev/pts";      MOUNTS+=("$ROOT/dev/pts")
	mount -t tmpfs tmpfs "$ROOT/run";           MOUNTS+=("$ROOT/run")
	mkdir -p "$ROOT/kiwi-src"
	mount --bind "$TOP" "$ROOT/kiwi-src";       MOUNTS+=("$ROOT/kiwi-src")
	mount -o remount,bind,ro "$ROOT/kiwi-src"
}
umount_chroot() {
	local i
	for ((i=${#MOUNTS[@]}-1; i>=0; i--)); do
		umount -l "${MOUNTS[$i]}" 2>/dev/null || true
	done
	MOUNTS=()
	rmdir "$ROOT/kiwi-src" 2>/dev/null || true
}
trap umount_chroot EXIT

# --------------------------------------------------------------------------- iso
build_iso() {
	[ -s "$BASE" ] || build_base
	log "Unpacking the base system"
	umount_chroot
	rm -rf "$ROOT"
	mkdir -p "$ROOT"
	tar --xattrs --xattrs-include='*' --numeric-owner -xpf "$BASE" -C "$ROOT"

	log "Customising (Kiwi OS $VERSION)"
	mount_chroot
	[ -n "$PROXY_CA" ] && cp "$PROXY_CA" "$ROOT/etc/kiwi-build-ca.crt"
	# apt settings for this build (the cached base may hold an older proxy address)
	{
		echo 'Acquire::Retries "5";'
		if [ -n "${HTTPS_PROXY:-${https_proxy:-}}" ]; then
			echo "Acquire::https::Proxy \"${HTTPS_PROXY:-$https_proxy}\";"
			[ -n "$PROXY_CA" ] && echo 'Acquire::https::CAInfo "/etc/kiwi-build-ca.crt";'
		fi
	} > "$ROOT/etc/apt/apt.conf.d/99mmdebstrap"
	cp /etc/resolv.conf "$ROOT/etc/resolv.conf" 2>/dev/null || true
	chroot "$ROOT" /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME=/root LANG=C.UTF-8 \
		KIWI_VERSION="$VERSION" HTTPS_PROXY="${HTTPS_PROXY:-}" \
		SSL_CERT_FILE="$([ -n "$PROXY_CA" ] && echo /etc/kiwi-build-ca.crt)" \
		bash /kiwi-src/debian/customize.sh
	umount_chroot
	# build-only files
	rm -f "$ROOT/etc/kiwi-build-ca.crt" "$ROOT"/etc/apt/apt.conf.d/99mmdebstrap
	: > "$ROOT/etc/resolv.conf"

	log "Compressing the system (squashfs, xz)"
	rm -rf "$ISO_DIR"
	mkdir -p "$ISO_DIR/live" "$ISO_DIR/boot/grub" "$ISO_DIR/kiwios"
	local kver
	kver="$(ls "$ROOT"/boot/vmlinuz-* | sort -V | tail -n1 | sed 's/.*vmlinuz-//')"
	cp "$ROOT/boot/vmlinuz-$kver" "$ISO_DIR/live/vmlinuz"
	cp "$ROOT/boot/initrd.img-$kver" "$ISO_DIR/live/initrd.img"
	mksquashfs "$ROOT" "$ISO_DIR/live/filesystem.squashfs" \
		-comp xz -Xbcj x86 -b 1M -noappend -no-progress \
		-wildcards -e 'proc/*' 'sys/*' 'dev/*' 'run/*' 'tmp/*' 'var/tmp/*' \
		'var/cache/apt/archives/*.deb' 'var/lib/apt/lists/*' 'root/.cache'
	du -sx --block-size=1 "$ROOT" | cut -f1 > "$ISO_DIR/live/filesystem.size"
	make_iso
}

# boot menu + hybrid ISO from $ISO_DIR (quick: "debian/build.sh repack")
make_iso() {
	log "Boot menu"
	local build_id="kiwios-$VERSION-$(date -u -d "@$SOURCE_DATE_EPOCH" +%Y%m%d%H%M%S)"
	echo "$build_id" > "$ISO_DIR/kiwios/kiwios.id"
	sed "s/@VERSION@/$VERSION/g" "$HERE/grub/grub.cfg" > "$ISO_DIR/boot/grub/grub.cfg"
	local theme="$ISO_DIR/boot/grub/themes/kiwi"
	mkdir -p "$theme"
	cp "$TOP"/buildroot-external/board/kiwios/grub/themes/kiwi/*.png "$theme/"
	sed "s/@VERSION@/$VERSION/g" "$TOP/buildroot-external/board/kiwios/grub/themes/kiwi/theme.txt" > "$theme/theme.txt"
	local range="0x20-0x7E,0xA0-0x17F,0x2010-0x206F,0x2190-0x21FF,0x2500-0x259F"
	local inter
	inter="$(find "$ROOT/usr/share/fonts" -name 'Inter-Regular.ttf' -o -name 'Inter*Regular*.otf' | head -n1)"
	[ -n "$inter" ] || inter="$(find "$TOP/dl" "$TOP/build" -name Inter-Regular.ttf 2>/dev/null | head -n1)"
	grub-mkfont -s 18 -r "$range" -o "$theme/inter_regular_18.pf2" "$inter"
	grub-mkfont -s 13 -r "$range" -o "$theme/inter_regular_13.pf2" "$inter"

	log "Building the hybrid BIOS/UEFI ISO"
	rm -f "$ISO"
	grub-mkrescue --compress=xz --fonts="" --locales="" --themes="" \
		--product-name="Kiwi OS" --product-version="$VERSION" \
		-o "$ISO" "$ISO_DIR" -- -volid "KIWIOS" 2>&1 | grep -v '^xorriso : UPDATE' || true
	[ -s "$ISO" ] || { echo "ERROR: ISO was not created" >&2; exit 1; }
	(cd "$OUT" && sha256sum "$(basename "$ISO")" > "$(basename "$ISO").sha256")
	log "$ISO: $(du -h "$ISO" | cut -f1)"
}

case "${1:-all}" in
	base) build_base ;;
	iso)  build_iso ;;
	repack) make_iso ;;
	all)  build_base; build_iso ;;
	*) sed -n '2,10p' "$0"; exit 1 ;;
esac
