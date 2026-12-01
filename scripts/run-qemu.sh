#!/usr/bin/env bash
#
# Run Kiwi OS interactively in QEMU.
#   scripts/run-qemu.sh [bios|uefi] [iso]      (MEM=1024 by default)
#
set -euo pipefail
MODE="${1:-bios}"
ISO="${2:-out/kiwios.iso}"
MEM="${MEM:-1024}"

ACCEL=(-cpu max)
[ -w /dev/kvm ] && ACCEL=(-enable-kvm -cpu host)

FW=()
if [ "$MODE" = uefi ]; then
	for f in /usr/share/ovmf/OVMF.fd /usr/share/OVMF/OVMF.fd /usr/share/qemu/OVMF.fd \
	         /usr/share/edk2/x64/OVMF.fd; do
		[ -f "$f" ] && { FW=(-bios "$f"); break; }
	done
fi

exec qemu-system-x86_64 "${ACCEL[@]}" "${FW[@]}" \
	-m "$MEM" -smp 2 \
	-cdrom "$ISO" -boot d \
	-device virtio-vga \
	-display gtk,zoom-to-fit=off \
	-device qemu-xhci -device usb-tablet \
	-nic user,model=virtio-net-pci \
	-serial stdio
