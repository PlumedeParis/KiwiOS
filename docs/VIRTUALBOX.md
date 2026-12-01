# Kiwi OS in VirtualBox

## Recommended VM settings

| Setting | Value |
|---|---|
| Type / Version | Linux / Other Linux (64-bit) |
| Memory | 1024 MB (minimum 512 MB) |
| CPUs | 1–2 |
| Firmware | BIOS (default) or EFI — both work; Secure Boot must be **off** |
| Graphics controller | **VMSVGA**, 32+ MB video memory, 3D acceleration off |
| Network | NAT (default), adapter type Intel PRO/1000 MT (default) or virtio-net |
| Storage | the ISO on the optical drive; no hard disk needed |
| Shared clipboard | General → Advanced → Bidirectional (optional) |
| Pointing device | USB Tablet or PS/2 Mouse (both work) |

## What works

* **Mouse integration** (no capture): `vboxguest` kernel driver / USB tablet.
* **Keyboard**: choose the layout in the boot menu (*Français* → AZERTY),
  in **Settings → Keyboard**, or by clicking the keyboard indicator in the panel.
* **Resizable screen**: resize the VM window, or use *View → Virtual Screen 1 → Resize to …*.
  Handled by `VBoxDRMClient` + `kiwi-autoresize`. You can also pick a resolution
  in **Settings → Display**.
* **Shared clipboard**: `VBoxClient --clipboard` (Wayland mode, wlr data-control
  protocol). Wayland clipboard support in VirtualBox is still young; text copy &
  paste is the most reliable.
* **Time sync, guest properties**: `VBoxService`.
* **Shared folders**: `sudo mount -t vboxsf <share> /mnt` (the `vboxsf` driver and
  `mount.vboxsf` are included).

## Troubleshooting

| Problem | Fix |
|---|---|
| Black screen after the boot menu | Boot *Advanced options → Safe graphics*; check the graphics controller is VMSVGA |
| "FATAL: No bootable medium found" | Attach the ISO to the optical drive (Settings → Storage) |
| EFI shows a shell / Secure Boot error | Disable Secure Boot (Settings → System → Motherboard) or use BIOS |
| Screen does not follow the window size | Make sure the controller is VMSVGA; *View → Auto-resize Guest Display* must be on |
| No network | Settings → Network: Adapter 1 enabled, Attached to NAT |
| Very slow / laggy | Give the VM 2 CPUs; keep 3D acceleration off |
| Out of memory with 512 MB | Use *Advanced options → Run from the boot medium* (default at 512 MB) |

Logs: `~/.cache/labwc.log` (desktop), `dmesg`, `/var/log/messages`.
Run `kiwi-info` for a quick overview.
