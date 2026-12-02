# Kiwi OS architecture

## Boot flow

```
 firmware (BIOS or UEFI)
   └─ GRUB 2 (El Torito BIOS image or EFI/BOOT/BOOTX64.EFI from grub-mkrescue)
        └─ boot/grub/grub.cfg  ── Kiwi theme, menu, kernel command line
             └─ /kiwios/vmlinuz + /kiwios/initrd.img
                  └─ initramfs /init  (BusyBox, ~1 MB)
                       1. finds the medium whose /kiwios/kiwios.id == build ID
                       2. copies rootfs.squashfs to a tmpfs ("toram") if RAM allows
                       3. squashfs (ro) + tmpfs (rw) → overlayfs on /newroot
                       4. moves /dev and /run, switch_root → /sbin/init
                  └─ BusyBox init (/etc/inittab)
                       /etc/init.d/rcS (quiet: output → /run/kiwi-boot.log, splash progress)
                         S00psplash, S01kiwi-early, S10udev, S30dbus, S35vboxguest,
                         S40network, S41sound, S70seatd, S99kiwi-ready
                       tty1: /usr/libexec/kiwi/session-manager (root)
                         ├─ first start: automatic login of /etc/kiwi/autologin ("kiwi")
                         ├─ later: login screen = cage + kiwi-greeter (user kiwi-greeter)
                         └─ su - <user> -c kiwi-session
                              └─ kiwi-appearance --init; dbus-run-session labwc
                                   └─ autostart: swaybg, waybar, kiwi-autoresize,
                                      kiwi-vbox-session, startup sound, kiwi-setup --first-run
```

## Login, lock and first run

| Piece | How it works |
|---|---|
| Automatic login | The live system logs in `kiwi` once per boot (`/etc/kiwi/autologin`). |
| Login screen | After logging out, `session-manager` starts `cage` running `kiwi-greeter` as the unprivileged `kiwi-greeter` user. The result (user, language, or restart/shut down) is passed back through `/run/kiwi-greeter/result`. |
| Lock screen | `kiwi-lock` (Super+L) uses the `ext-session-lock-v1` protocol through gtk-session-lock, so the compositor itself guarantees nothing is shown until it unlocks. |
| Password check | `/usr/libexec/kiwi/kiwi-checkpass` (setuid, ~100 lines of C, libxcrypt) checks a password against `/etc/shadow`. Users can only check their own password; the login screen's group may check regular accounts. 2 s delay after a failure. |
| First run | `kiwi-setup --first-run` (language, keyboard, network, done) until `~/.config/kiwi/setup-done` exists. A language change logs the user straight back in once (`/run/kiwi/relogin`, honoured only when the file is owned by that user). |

## Appearance

`kiwi-appearance` applies the style (dark, light, high contrast) and wallpaper:
GTK (`~/.config/gtk-3.0/settings.ini` → Kiwi or Kiwi-HighContrast theme),
window frames (`~/.config/labwc/themerc-override`), panel
(`~/.config/waybar/style.css`), terminal (`~/.config/foot/colors.ini`),
launcher (`~/.config/fuzzel/fuzzel.ini`) and wallpaper (`swaybg`, the 4K file
only on screens wider than 2560 px). All of these come from
`design/tokens.json` via `scripts/gen-theme.py`.

## Kernel command line options

| Option | Effect |
|---|---|
| `kiwi.toram=auto\|yes\|no` | copy the system to RAM (`auto`: if RAM > squashfs + 400 MiB) |
| `kiwi.lang=en\|fr` | UI language (sets `LANG`) |
| `kiwi.kbd=<xkb layout>` | keyboard layout for the desktop and the console, e.g. `fr`, `de`, `us` |
| `kiwi.nogui` | do not start the desktop (text console) |
| `kiwi.safegfx` | software cursor; combine with `nomodeset` for firmware framebuffer only |
| `kiwi.gl` | use the wlroots GLES renderer instead of pixman |
| `kiwi.contrast=high` | start with the high-contrast appearance |
| `kiwi.debug` | verbose initramfs and a rescue shell before `switch_root` |

## Serial console markers (used by CI)

`S99kiwi-ready` writes these lines to `ttyS0` when a UART exists:

| Marker | Meaning |
|---|---|
| `KIWIOS-BOOT-OK version=… uptime=…` | all init scripts ran |
| `KIWIOS-NET-OK ip=… gw=…` | DHCP lease obtained |
| `KIWIOS-DESKTOP-OK uptime=…` | labwc started and ran its autostart |

`scripts/qemu-boot-test.sh` requires all three.

## Graphics

* VirtualBox **VMSVGA** → `vmwgfx` DRM driver; VBoxVGA/VBoxSVGA → `vboxvideo`;
  QEMU → `bochs`, `virtio-gpu`, `qxl`, `cirrus`; anything else → `simpledrm`/`efifb`.
* labwc (wlroots 0.19) runs with the **pixman** software renderer by default:
  reliable on all virtual GPUs and plenty fast for a 2D desktop.
  Mesa (softpipe, svga, virgl) is included for EGL/GBM, which wlroots links against.
* **Resizing**: `VBoxDRMClient` (root daemon, from `S35vboxguest`) passes the
  VM window size to `vmwgfx`; the kernel emits a DRM hotplug event and
  `kiwi-autoresize` applies the new preferred mode with `wlr-randr`. The same
  mechanism works with QEMU's `virtio-gpu`.

## Packages

Buildroot provides almost everything. `buildroot-external/package/` adds:

| Package | Why |
|---|---|
| `labwc` 0.9.8 | Openbox-like Wayland compositor (needs wlroots 0.19, in Buildroot) |
| `libsfdo` | freedesktop helpers used by labwc for window icons |
| `gtk-layer-shell` | panel support for GTK3 apps (used by Waybar) |
| `waybar` 0.14.0 | panel: launcher buttons, task bar, network, CPU, memory, clock |
| `fuzzel` 1.15.0 | application launcher (Super key) and power menu |
| `vbox-guest-utils` 7.2.22 | VBoxService, VBoxDRMClient, VBoxClient from the official Guest Additions ISO |
| `kiwi-apps` | the Python/GTK3 Kiwi apps (setup, settings, files, editor, viewer, calculator, monitor, login and lock screens), desktop entries and icons |
| `kiwi-fonts` | Inter 4.1 and JetBrains Mono 2.304 (SIL OFL) |
| `gtk-session-lock` 0.2.0 | GTK 3 lock screens with `ext-session-lock-v1` |
| `kiwi-auth` | `kiwi-checkpass` password helper |

GitHub-hosted sources are fetched with Buildroot's `git` method (reproducible
tarballs generated by Buildroot); others use release tarballs with SHA-256 hashes.

## Size budget (approximate, uncompressed)

| Component | Size |
|---|---|
| Kernel (bzImage) | ~13 MB |
| glibc + locales (en, fr) | ~15 MB |
| Mesa | ~25 MB |
| GTK3 + GLib + Pango + HarfBuzz + Cairo | ~35 MB |
| Python 3 (bytecode only) + PyGObject | ~25 MB |
| Icons, fonts, themes | ~15 MB |
| NetSurf | ~6 MB |
| labwc, Waybar, foot, fuzzel, misc | ~15 MB |

The root filesystem is compressed with zstd squashfs (~40 %).

## Customising

* Packages: `make menuconfig`, then `make savedefconfig` to update `kiwios_defconfig`.
* Kernel: `make linux-menuconfig` (or edit `board/kiwios/linux.fragment`).
* Desktop defaults: `overlay/etc/xdg/{labwc,waybar,foot,fuzzel}`, `overlay/etc/gtk-3.0/`.
* Artwork: edit `artwork/*.svg`, run `make artwork`.
