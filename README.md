<p align="center">
  <img src="artwork/logo/kiwi-lockup-dark.svg#gh-light-mode-only" height="56" alt="Kiwi OS">
  <img src="artwork/logo/kiwi-lockup-light.svg#gh-dark-mode-only" height="56" alt="Kiwi OS">
</p>

<p align="center">A simple, private desktop for your virtual machines.</p>

Kiwi OS comes in two editions:

| | **Kiwi OS 2** | **Kiwi OS Lite** |
|---|---|---|
| Works like | Windows in a virtual machine: install once, it keeps your files, apps and settings | A live disc: nothing is installed, nothing is kept |
| Download | `kiwios-2.x-x86_64.iso`, about 500 MB | `kiwios-1.x-x86_64.iso`, about 80 MB |
| Base | Debian 13 "trixie" | Buildroot |
| Browser | Firefox (DuckDuckGo, uBlock Origin, tracking protection) | NetSurf |
| Apps | Kiwi Store: install and remove apps (Debian and Flathub) | Built-in apps only |
| First start | Creates your account (name, password, language, time zone) | Language and keyboard |
| Memory | 2 GB minimum, 4 GB recommended | 512 MB minimum |
| Build | `make full` | `make iso` |

## Kiwi OS 2

**Install it in VirtualBox: see [docs/INSTALL.md](docs/INSTALL.md).**

- **Installer.** Boot the ISO in a virtual machine with a virtual hard disk
  (32 GB recommended): choose the language and the disk, click Install. Five
  minutes later Kiwi OS starts from its own disk. Only the virtual disk is
  touched, never your real computer.
- **First start, like a new PC.** Language, keyboard layout, time zone, then
  your account: name, user name, password and computer name. The account is
  an administrator.
- **Login and lock screens** with your password; Log out, Restart and Shut down
  from the Kiwi menu (top left) or the login screen.
- **Firefox** with DuckDuckGo, uBlock Origin, strict tracking protection, no
  telemetry or sponsored content, and Private windows.
- **Kiwi Store.** 69 hand-picked apps and games (including Windows App Support) in 8 categories, with
  category buttons and search. Apps: Discord, Signal, Telegram, Brave,
  Chromium, Zoom, Slack, Thunderbird, Spotify, VLC, OBS Studio, FreeTube,
  LibreOffice, ONLYOFFICE, Obsidian, GIMP, Krita, Blender, VS Code, Godot,
  KeePassXC, Bitwarden... Learning: GCompris, Tux Paint, Stellarium, KTouch,
  Anki, GeoGebra. Games: SuperTuxKart, SuperTux, Luanti, Battle for Wesnoth,
  OpenTTD, Mindustry, OpenRA, Shattered Pixel Dungeon, Hedgewars, Pixel
  Wheels, Neverball, Frozen Bubble, Pingus, Teeworlds, Freedoom, Chess,
  Sudoku, Solitaire and more. Install, open and remove them in one click,
  with progress; install all updates from the Updates tab. Apps come from
  Debian (small, they share libraries) and Flathub (bigger, for apps Debian
  does not have). The Store checks free disk space first and warns when a
  game needs 3D acceleration that is turned off.
- **Automatic security updates** (can be turned off during the first start).
- **The Kiwi glass desktop** (new in 2.1): a translucent top bar with the
  Kiwi menu, the active app and a Control Center; a floating Dock with
  magnification, running-app dots and a Trash; Launchpad with search; windows
  with rounded corners, soft shadows and red/yellow/green buttons; glass
  notifications; Dark and Light styles; colourful app icons and the new Flow
  wallpaper. Apps: Files (with Trash), Text Editor, Image Viewer, Calculator,
  System Monitor, Screenshot and Settings, in English and French.
- **Desktop with widgets** (new in 2.3): files, folders and apps on the
  desktop, a Trash that keeps deleted files until you empty it, and Clock,
  Calendar, Notes and System Monitor widgets you can place anywhere.
- **Four 4K wallpapers** (new in 2.3): Cosmic Cliffs (James Webb Space
  Telescope), Milky Way (ESO), Aurora and Lagoon (seen from the ISS). Credits
  in [CREDITS.md](CREDITS.md).
- **Kiwi Tour** (new in 2.3): a one-minute guided tour at the first login.
- **Windows programs** (new in 2.3): double-click an .exe or .msi file. Wine
  is downloaded only the first time (about 130 MB); many apps and older games
  work, not all.
- **Plugins** (new in 2.4): add-ons with a button in the top bar, from the
  Kiwi Store's Plugins tab. **Kiwi AI** is a private assistant that runs on
  your computer (Small: about 1.4 GB, Large: about 3.1 GB) and asks before
  doing anything; the **Screen Recorder** records the screen with sound.
  New in 2.5: **Quick Translate** (English ↔ French, offline), **Speed Test**
  and **Network Usage**. New in 2.8: a free **VPN** (Riseup VPN: no account,
  no ads, no logs).
  Nothing is installed until you choose it. You can also make your own:
  [docs/PLUGINS.md](docs/PLUGINS.md).
- **Game mode** (new in 2.6): when a game is full screen, the processor runs
  at full speed and the split-lock slowdown is turned off
  ([GameMode](https://github.com/FeralInteractive/gamemode)); full-screen
  games also get variable refresh rate (FreeSync, G-Sync compatible) and,
  if they ask, tearing for the lowest input lag. Background updates give way
  to the desktop and your games.
- **Kiwi Store**: a **Stop** button for downloads (new in 2.6) and faster
  app removal.
- **Window animations** (new in 2.7): windows fade in and out, and minimise
  into their Dock icon. Short and light; *Reduce motion* turns them off.
  Kiwi apps also open faster.
- **Real full screen** (new in 2.9): the green window button or F11 fills
  the whole screen; touch the bottom of the screen for the Dock. Games keep a
  steady mouse (no more camera that keeps turning).
- **Notification Center** (new in 2.10): recent notifications in the Control
  Center, battery on laptops, Settings search, a wallpaper crossfade and
  gentler buttons and switches everywhere.
- **Light on resources**: no blur or GPU effects are required; the Dock and
  top bar sleep when nothing changes, and the desktop uses the GPU only when
  the virtual machine really has 3D acceleration.
  Tips: [Best performance](docs/INSTALL.md#best-performance).
- **VirtualBox integration**: mouse integration, automatic screen resize,
  shared clipboard, shared folders.

### How it works

The ISO is a live Debian system (`live-boot`) that starts the installer in a
full-screen kiosk (`greetd` + `cage`). The installer partitions the chosen disk
(GPT: BIOS boot, EFI system, ext4 root), copies the system, and installs GRUB
for both BIOS and UEFI. When the installed system starts for the first time,
`greetd` runs the first-start setup, which creates the account through a small
root helper, then logs in. After that, `greetd` shows the Kiwi login screen.
The Store installs apps through a root helper that only accepts apps from its
catalogue (`apt` for Debian apps, `flatpak` for Flathub apps). Windows
programs run in Wine from Flathub (the 64-bit "wow64" build, which also runs
32-bit programs without any 32-bit Linux libraries). Details in
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Kiwi OS Lite

A small, fast live system that runs from memory.

### At a glance

| | |
|---|---|
| **Download size** | 79 MB ISO (hybrid BIOS/UEFI) |
| **Memory** | 512 MB minimum, 1 GB recommended; ~140 MB in use on an idle desktop |
| **Base** | Buildroot 2026.02 LTS, Linux 6.18 LTS, glibc, BusyBox init |
| **Desktop** | Wayland: labwc window manager, Waybar panel, fuzzel launcher |
| **Look** | Inter typeface, neutral grays with one accent colour (7 to choose from); Dark, Light and High contrast |
| **Languages** | English and French |

### Screenshots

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

### What's included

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

### Run in VirtualBox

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

#### QEMU

```sh
qemu-system-x86_64 -enable-kvm -m 1024 -cdrom kiwios-<version>-x86_64.iso \
  -device virtio-vga -display gtk -nic user,model=virtio-net-pci \
  -device intel-hda -device hda-duplex
# UEFI: add -bios /usr/share/ovmf/OVMF.fd
```

#### USB stick

The ISO is hybrid and can be written directly (this erases the stick):
`sudo dd if=kiwios-<version>-x86_64.iso of=/dev/sdX bs=4M status=progress conv=fsync`

## Build from source

### Kiwi OS 2

Requirements: a Debian 13 or Ubuntu 24.04 host with root access, `mmdebstrap`,
`squashfs-tools`, `xorriso`, `mtools`, `grub-pc-bin`, `grub-efi-amd64-bin`,
about 15 GB of free disk space and an internet connection. A build takes
about 20 minutes.

```sh
make full          # out/kiwios-full.iso and its .sha256
make full-repack   # only rebuild the ISO after changing debian/grub/grub.cfg
```

Everything specific to Kiwi OS 2 is in [`debian/`](debian): the package list,
the build script, the script that configures the system, the boot menu, and
the files added to the system (`debian/overlay`). The desktop apps and themes
are shared with Kiwi OS Lite.

### Kiwi OS Lite

Requirements: a Linux host (Debian or Ubuntu shown), about 30 GB of free disk
space and 1–3 hours for the first build.

```sh
sudo apt-get install -y build-essential bc cpio rsync unzip file wget git python3 \
     grub-common grub-pc-bin grub-efi-amd64-bin xorriso mtools \
     qemu-system-x86 ovmf                      # QEMU and OVMF only for testing
git clone https://github.com/PlumedeParis/KiwiOS.git && cd KiwiOS
make iso      # builds out/kiwios.iso and out/kiwios.iso.sha256 (Kiwi OS Lite)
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

#### Continuous integration and releases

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
debian/                     Kiwi OS 2: package list, build and configure scripts, boot menu, overlay
buildroot-external/         Kiwi OS Lite: Buildroot external tree (also the shared Kiwi apps)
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
