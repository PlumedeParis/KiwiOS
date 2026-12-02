<p align="center">
  <img src="artwork/logo/kiwi-lockup-dark.svg#gh-light-mode-only" height="56" alt="Kiwi OS">
  <img src="artwork/logo/kiwi-lockup-light.svg#gh-dark-mode-only" height="56" alt="Kiwi OS">
</p>

<p align="center">A small, fast Linux desktop that runs from memory.</p>

Kiwi OS is a lightweight live operating system built with
[Buildroot](https://buildroot.org): Linux 6.18, glibc, BusyBox and a quiet
Wayland desktop. It boots from a single ~80 MB ISO on BIOS or UEFI, copies
itself into memory and is ready in a few seconds. It is designed to run well in
VirtualBox and QEMU, even with 512 MB of RAM.

![Kiwi OS desktop](docs/screenshots/desktop.png)

## At a glance

| | |
|---|---|
| **Download size** | 79 MB ISO (hybrid BIOS/UEFI) |
| **Memory** | 512 MB minimum, 1 GB recommended; ~140 MB in use on an idle desktop |
| **Base** | Buildroot 2026.02 LTS, Linux 6.18 LTS, glibc, BusyBox init |
| **Desktop** | Wayland: labwc window manager, Waybar panel, fuzzel launcher |
| **Look** | Inter typeface, neutral grays with one accent colour (7 to choose from); Dark, Light and High contrast |
| **Languages** | English and French |

## Screenshots

| | |
|---|---|
| ![Boot menu](docs/screenshots/boot-menu.png) Boot menu | ![Boot splash](docs/screenshots/boot-splash.png) Boot splash |
| ![First run: welcome](docs/screenshots/firstrun-welcome.png) First run: language | ![First run: keyboard](docs/screenshots/firstrun-keyboard.png) First run: keyboard |
| ![First run: network](docs/screenshots/firstrun-network.png) First run: network | ![First run: done](docs/screenshots/firstrun-done.png) First run: done |
| ![Login screen](docs/screenshots/login.png) Login screen | ![Lock screen](docs/screenshots/lock.png) Lock screen |
| ![Start menu](docs/screenshots/start-menu.png) Start menu | ![Terminal](docs/screenshots/terminal.png) Terminal with `kiwi-info` |
| ![Files](docs/screenshots/files.png) Files | ![Text Editor](docs/screenshots/text-editor.png) Text Editor |
| ![Image Viewer](docs/screenshots/image-viewer.png) Image Viewer | ![Calculator](docs/screenshots/calculator.png) Calculator |
| ![System Monitor](docs/screenshots/system-monitor.png) System Monitor | ![Web Browser](docs/screenshots/web-browser.png) Web Browser |
| ![Settings: Appearance](docs/screenshots/settings-appearance.png) Settings: Appearance | ![Settings: Sound](docs/screenshots/settings-sound.png) Settings: Sound |
| ![Light style](docs/screenshots/style-light.png) Light style | ![High contrast](docs/screenshots/style-highcontrast.png) High contrast |
| ![Private Browsing](docs/screenshots/browser-private.png) Private Browsing | ![Screenshot tool](docs/screenshots/screenshot-tool.png) Screenshot (Print Screen) |
| ![Teal accent](docs/screenshots/accent-teal.png) Teal accent colour | ![Browser in Light style](docs/screenshots/browser-light.png) Browser in Light style |

All screenshots are taken automatically in QEMU from the release ISO.

## What's included

- **Live system in memory.** The compressed system is copied to RAM at boot
  when there is room; nothing is written to your disk.
- **Desktop.** A Windows-style taskbar: Start button, pinned apps, open
  windows, keyboard layout, network, volume and clock. The Start menu (Super
  key) lists every app with a search box and has Lock, Log out, Restart and
  Shut down. Super+L locks, Print Screen takes a screenshot.
- **Apps.** Terminal (foot), Files, Text Editor, Web Browser (NetSurf), Image
  Viewer, Calculator, System Monitor and Settings.
- **First run.** Four short screens: language, keyboard layout, network, done.
- **Login and lock screens**, with the password checked against the system.
- **Settings.** Appearance (Dark, Light or High contrast, 7 accent colours,
  6 wallpapers or your own picture), keyboard layout (including French AZERTY),
  language, network status, sound and display.
- **Web browser.** NetSurf with DuckDuckGo search, ad blocking, "Do Not Track",
  and Private Browsing windows that forget everything when closed.
- **Sound.** Volume control in the panel and a few quiet system sounds you can
  turn off in Settings.
- **Accessibility.** WCAG AA contrast throughout, a High contrast style and a
  "Start with high contrast" boot option.
- **Command line.** `kiwi-info`, `kiwi-extras` (optional tools such as `jq`,
  `micro`, `ncdu`), `curl`, `wget`, `ping`, `nano`, `htop`, `sudo`.
- **VirtualBox integration.** VMSVGA graphics, mouse integration, automatic
  screen resize and shared clipboard.

## Run in VirtualBox

1. Download `kiwios-<version>-x86_64.iso` from the
   [Releases](../../releases) page.
2. In VirtualBox, click **New**:
   - Name `Kiwi OS`, select the ISO image, Type **Linux**, Version
     **Other Linux (64-bit)**, and tick **Skip Unattended Installation**.
   - Memory **1024 MB** (512 MB works), 1–2 processors. *Enable EFI* is optional.
   - **Do not add a virtual hard disk.**
3. Open **Settings**:
   - Display: Graphics Controller **VMSVGA**, 3D acceleration off.
   - Network: **NAT**.
   - Optional: General → Advanced → Shared Clipboard **Bidirectional**.
4. Click **Start** and press Enter at the boot menu. Choose *Démarrer Kiwi OS
   en français* for French and an AZERTY keyboard.

The live session logs in automatically. The password for user `kiwi` is
`kiwi` (used by the login and lock screens). If the screen stays black, choose
*Advanced options → Start with safe graphics*. More in
[docs/VIRTUALBOX.md](docs/VIRTUALBOX.md).

### QEMU

```sh
qemu-system-x86_64 -enable-kvm -m 1024 -cdrom kiwios-<version>-x86_64.iso \
  -device virtio-vga -display gtk -nic user,model=virtio-net-pci \
  -device intel-hda -device hda-duplex
# UEFI: add -bios /usr/share/ovmf/OVMF.fd
```

### USB stick

The ISO is hybrid and can be written directly (this erases the stick):
`sudo dd if=kiwios-<version>-x86_64.iso of=/dev/sdX bs=4M status=progress conv=fsync`

## Build from source

Requirements: a Linux host (Debian or Ubuntu shown), about 30 GB of free disk
space and 1–3 hours for the first build.

```sh
sudo apt-get install -y build-essential bc cpio rsync unzip file wget git python3 \
     grub-common grub-pc-bin grub-efi-amd64-bin xorriso mtools \
     qemu-system-x86 ovmf                      # QEMU and OVMF only for testing
git clone https://github.com/PlumedeParis/KiwiOS.git && cd KiwiOS
make iso      # builds out/kiwios.iso and out/kiwios.iso.sha256
make test     # headless boot tests in QEMU (BIOS, UEFI, 512 MB)
make qemu     # try it in a QEMU window
```

| Target | Purpose |
|---|---|
| `make theme` | Regenerate theme files from `design/tokens.json` (checks WCAG contrast) |
| `make artwork` | Regenerate logo, wallpapers, icons and sounds (needs `rsvg-convert`, ImageMagick, numpy, fonttools) |
| `make menuconfig`, `make linux-menuconfig` | Change packages or the kernel; `make savedefconfig` to keep the result |
| `make br-<package>-rebuild` | Rebuild one Buildroot package |
| `make clean` | Remove the build output |

### Continuous integration and releases

`.github/workflows/build.yml` builds the ISO on pull requests, manual runs and
`v*` tags. It checks that the theme files match the tokens, boots the ISO in
QEMU (BIOS, UEFI and 512 MB) and fails unless boot, network and desktop all
come up. On a tag, the ISO and its checksum are published as a GitHub Release.
The ISO itself is never committed to the repository.

## Design

The look is defined once in [`design/tokens.json`](design/tokens.json) and
documented in [`docs/DESIGN.md`](docs/DESIGN.md): colours, typography,
spacing, radii, logo usage and writing style.

## Repository layout

```
Makefile                    make iso, make test, make theme, make artwork
VERSION, CHANGELOG.md       release version and history
design/tokens.json          design tokens (single source of truth)
artwork/                    logo, icons and wallpaper previews (generated)
buildroot-external/         Buildroot external tree
  configs/kiwios_defconfig  system configuration
  board/kiwios/             kernel fragment, initramfs, GRUB menu and theme, build scripts
  overlay/                  files added to the system (session, themes, scripts, sounds, wallpapers)
  package/                  custom packages (labwc, waybar, fuzzel, fonts, apps, lock screen, ...)
scripts/                    theme and artwork generators, QEMU run and boot test
docs/                       design system, architecture, VirtualBox notes, screenshots
CREDITS.md                  fonts, icons and asset licences
```

See also [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## License

Kiwi OS scripts, apps, themes and artwork: MIT (see [LICENSE](LICENSE)).
Wallpapers and sounds: CC0. Third-party software and fonts keep their own
licences; see [CREDITS.md](CREDITS.md) and `make br-legal-info`.
