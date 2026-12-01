# Kiwi OS — build plan

## Goals

| Goal | Target |
|------|--------|
| ISO size | < 300 MB (hard limit 1 GB) |
| Boot time | < 10 s to desktop in a VM |
| RAM | runs with 512 MB |
| Build | `make iso` → `out/kiwios.iso`, reproducible (pinned Buildroot, toolchain, kernel, packages) |

## Key decisions

| Area | Choice | Why |
|------|--------|-----|
| Build system | Buildroot **2026.02.3 LTS** (pinned git tag) via `BR2_EXTERNAL` | Small, reproducible, no distro baggage |
| Toolchain | Bootlin x86-64 **glibc** stable (prebuilt) | Saves ~20 min per CI build; glibc runs the prebuilt VirtualBox guest tools |
| Kernel | Linux **6.18 LTS**, `x86_64_defconfig` + `board/kiwios/linux.fragment` | VMSVGA (vmwgfx), vboxguest, virtio, squashfs/overlayfs built in |
| Init | BusyBox init + eudev + seatd | Fast boot (no systemd), udev needed by wlroots/libinput |
| Display | Wayland: **labwc** (wlroots 0.19) + **Waybar** panel + **fuzzel** launcher + swaybg | Light Openbox-like stacking compositor |
| Renderer | wlroots **pixman** (software) by default | Works on any virtual GPU, no 3D acceleration needed |
| Apps | foot (terminal), NetSurf GTK3 (browser), htop, and small Python/GTK3 Kiwi apps: Files, Text Editor, Image Viewer, Calculator, System Monitor, Settings, Welcome | PCManFM needs Xorg; our own apps keep everything native Wayland and tiny |
| Boot | GRUB 2 hybrid ISO (BIOS El Torito + UEFI + isohybrid MBR) built by `grub-mkrescue` | Works in VirtualBox (BIOS or EFI), QEMU, and when `dd`ed to USB |
| Live mode | Tiny custom initramfs → finds ISO → copies `rootfs.squashfs` **to RAM** → overlayfs (tmpfs upper) → `switch_root` | Runs entirely from RAM; "from media" entry for very low RAM |
| VirtualBox | Kernel drivers (vmwgfx, vboxguest, vboxvideo, e1000) + VBoxService/VBoxDRMClient from the official Guest Additions | Auto-resize; mouse integration works out of the box |

## Build steps

1. Skeleton: Makefile, scripts, docs.
2. `buildroot-external/`: `external.desc`, defconfig, kernel fragment.
3. Custom packages: labwc, gtk-layer-shell, waybar, fuzzel, vbox-guest-utils.
4. Branding: SVG logo, wallpaper, splash, GRUB theme (rendered to PNG by `scripts/render-artwork.sh`).
5. Root filesystem overlay: init scripts, auto-login session, labwc/Waybar config, Kiwi apps, `kiwi-info`.
6. Image: initramfs + GRUB config + `post-image.sh` → `kiwios.iso`.
7. Tests: `scripts/qemu-boot-test.sh` boots BIOS and UEFI headless and waits for `KIWIOS-BOOT-OK` on the serial console.
8. CI: GitHub Actions build on tags/PRs/manual, cache `dl/` and ccache, boot test, upload Release asset on `v*` tags.
