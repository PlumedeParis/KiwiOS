#!/usr/bin/env bash
# Verify that the host has everything needed to build the Kiwi OS ISO.
set -u
missing=()
need() { command -v "$1" >/dev/null 2>&1 || missing+=("$1 (package: ${2:-$1})"); }

for t in make gcc g++ patch perl python3 rsync cpio unzip bc file wget git which; do
    need "$t"
done
need grub-mkrescue grub-common
need xorriso
need mformat mtools
[ -d /usr/lib/grub/i386-pc ]    || missing+=("GRUB BIOS modules (package: grub-pc-bin)")
[ -d /usr/lib/grub/x86_64-efi ] || missing+=("GRUB UEFI modules (package: grub-efi-amd64-bin)")

if [ ${#missing[@]} -gt 0 ]; then
    echo "Missing host dependencies:" >&2
    printf '  - %s\n' "${missing[@]}" >&2
    cat >&2 <<'MSG'

On Debian/Ubuntu install them with:
  sudo apt-get install -y build-essential bc cpio rsync unzip file wget git python3 \
       grub-common grub-pc-bin grub-efi-amd64-bin xorriso mtools
MSG
    exit 1
fi
echo "Host dependencies OK"
