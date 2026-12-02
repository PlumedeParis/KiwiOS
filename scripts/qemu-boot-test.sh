#!/usr/bin/env bash
#
# Headless QEMU boot test for the Kiwi OS ISO.
#
#   scripts/qemu-boot-test.sh [iso] [bios|uefi] [memory-MiB]
#
# Boots the ISO with the default GRUB entry and watches the serial console:
#   KIWIOS-BOOT-OK     (required) init finished          -> boot works
#   KIWIOS-NET-OK      (required) DHCP lease obtained    -> networking works
#   KIWIOS-DESKTOP-OK  (required) labwc session started  -> desktop works
# Fails on kernel panic, rescue shell or timeout.
#
set -euo pipefail
ISO="${1:-out/kiwios.iso}"
MODE="${2:-bios}"
MEM="${3:-1024}"
TIMEOUT="${TIMEOUT:-300}"
LOG_DIR="${LOG_DIR:-$(dirname "$ISO")}"
LOG="$LOG_DIR/boot-test-$MODE-${MEM}M.log"
mkdir -p "$LOG_DIR"
: > "$LOG"

[ -f "$ISO" ] || { echo "ISO not found: $ISO" >&2; exit 2; }

if [ -w /dev/kvm ]; then
	ACCEL=(-enable-kvm -cpu host)
	accel_name=KVM
else
	ACCEL=(-cpu max)
	accel_name="TCG (no KVM - slow)"
	TIMEOUT=$((TIMEOUT * 2))
fi

FW=()
if [ "$MODE" = uefi ]; then
	for f in /usr/share/ovmf/OVMF.fd /usr/share/OVMF/OVMF.fd /usr/share/qemu/OVMF.fd \
	         /usr/share/edk2/x64/OVMF.fd /usr/share/edk2-ovmf/x64/OVMF.fd; do
		[ -f "$f" ] && { FW=(-bios "$f"); break; }
	done
	[ ${#FW[@]} -gt 0 ] || { echo "OVMF firmware not found (apt install ovmf)" >&2; exit 2; }
fi

echo "==> Booting $ISO ($MODE, ${MEM} MiB, $accel_name), timeout ${TIMEOUT}s"
qemu-system-x86_64 "${ACCEL[@]}" "${FW[@]}" \
	-m "$MEM" -smp 2 \
	-drive file="$ISO",media=cdrom,readonly=on,if=ide \
	-boot d \
	-vga std -display none \
	-nic user,model=e1000 \
	-serial file:"$LOG" -monitor none \
	-no-reboot &
QEMU_PID=$!
trap 'kill $QEMU_PID 2>/dev/null || true' EXIT

start=$(date +%s)
boot_ok= net_ok= desk_ok=
result=1
while :; do
	sleep 1
	elapsed=$(( $(date +%s) - start ))
	if [ -z "$boot_ok" ] && grep -q "KIWIOS-BOOT-OK" "$LOG"; then
		boot_ok=$elapsed; echo "    boot OK after ${elapsed}s: $(grep -a -m1 KIWIOS-BOOT-OK "$LOG" | tr -d '\r')"
	fi
	if [ -z "$net_ok" ] && grep -q "KIWIOS-NET-OK" "$LOG"; then
		net_ok=$elapsed; echo "    network OK: $(grep -a -m1 KIWIOS-NET-OK "$LOG" | tr -d '\r')"
	fi
	if [ -z "$desk_ok" ] && grep -q "KIWIOS-DESKTOP-OK" "$LOG"; then
		desk_ok=$elapsed; echo "    desktop OK after ${elapsed}s"
	fi
	if [ -n "$boot_ok" ] && [ -n "$net_ok" ] && [ -n "$desk_ok" ]; then
		result=0; break
	fi
	if grep -qaE "Kernel panic|rescue shell|KIWIOS-(NET|DESKTOP)-TIMEOUT" "$LOG"; then
		echo "!!  failure detected on the serial console"
		sleep 6     # let the guest print its diagnostics
		break
	fi
	if ! kill -0 $QEMU_PID 2>/dev/null; then
		echo "!!  QEMU exited unexpectedly"; break
	fi
	if [ $elapsed -ge "$TIMEOUT" ]; then
		echo "!!  timeout after ${TIMEOUT}s"; break
	fi
done

if [ $result -ne 0 ]; then
	echo "---- last 60 lines of the serial console ($LOG) ----"
	tail -n 60 "$LOG" | tr -d '\r'
	echo "FAIL: $MODE boot test"
	exit 1
fi
echo "PASS: $MODE boot test (${MEM} MiB): boot ${boot_ok}s, desktop ${desk_ok}s"
