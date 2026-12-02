<p align="center">
  <img src="artwork/kiwi-logo.svg" width="128" alt="Kiwi OS logo">
</p>

<h1 align="center">Kiwi OS</h1>

<p align="center"><b>A tiny, fast, friendly Linux live desktop — small · fast · fresh</b></p>

Kiwi OS is a very lightweight Linux distribution built from scratch with
[Buildroot](https://buildroot.org): the Linux kernel, glibc, BusyBox and a
minimal Wayland desktop (labwc + Waybar), packed into a hybrid BIOS/UEFI
live ISO. It boots in seconds, runs completely from RAM and is designed to work
great in **VirtualBox** and **QEMU**.

| | |
|---|---|
| **ISO size** | ~72 MB (target < 300 MB) |
| **RAM** | runs with 512 MB, 1 GB recommended |
| **Boot** | GRUB (BIOS + UEFI) → desktop in a few seconds |
| **Base** | Buildroot 2026.02 LTS · Linux 6.18 LTS · glibc · BusyBox init |
| **Desktop** | Wayland: labwc (window manager) · Waybar (panel) · fuzzel (launcher) |
| **Theme** | dark gray with kiwi-green accents (`#8EE000`) |

## Screenshots

![Kiwi OS desktop](docs/screenshots/desktop-welcome.png)

| | |
|---|---|
| <img src="docs/screenshots/grub-menu.png" width="420" alt="Boot menu (BIOS & UEFI)"><br>Boot menu (BIOS & UEFI) | <img src="docs/screenshots/launcher.png" width="420" alt="App launcher (Super key)"><br>App launcher (Super key) |
| <img src="docs/screenshots/terminal-kiwi-info.png" width="420" alt="Terminal with kiwi-info"><br>Terminal with kiwi-info | <img src="docs/screenshots/files.png" width="420" alt="Files"><br>Files |
| <img src="docs/screenshots/text-editor.png" width="420" alt="Text Editor"><br>Text Editor | <img src="docs/screenshots/image-viewer.png" width="420" alt="Image Viewer"><br>Image Viewer |
| <img src="docs/screenshots/calculator.png" width="420" alt="Calculator"><br>Calculator | <img src="docs/screenshots/system-monitor.png" width="420" alt="System Monitor"><br>System Monitor |
| <img src="docs/screenshots/settings-keyboard.png" width="420" alt="Settings: keyboard layout"><br>Settings: keyboard layout | <img src="docs/screenshots/web-browser.png" width="420" alt="Web browser (NetSurf)"><br>Web browser (NetSurf) |
| <img src="docs/screenshots/power-menu.png" width="420" alt="Power menu"><br>Power menu |

_Kiwi OS 1.0.0 running in QEMU (1280×800)._

## Features

- **Live mode from RAM**: the compressed system is copied to RAM at boot (when
  there is enough memory); nothing is written to your disk.
- **Boot menu**: English / Français (AZERTY), load-to-RAM, low-memory mode,
  safe graphics, text console, UEFI firmware settings.
- **Desktop**: labwc stacking window manager, bottom panel with app launcher,
  task bar, network, CPU, memory, keyboard layout and clock; automatic login.
- **Apps**
  | App | Program |
  |---|---|
  | Terminal | `foot` |
  | File manager | Kiwi Files (`kiwi-files`) |
  | Text editor | Kiwi Text Editor (`kiwi-edit`) |
  | Web browser | NetSurf (`netsurf-gtk3`) |
  | Image viewer | Kiwi Image Viewer (`kiwi-view`) |
  | Calculator | Kiwi Calculator (`kiwi-calc`) |
  | System monitor | Kiwi System Monitor (`kiwi-monitor`), `htop` |
  | Settings | Kiwi Settings (`kiwi-settings`): keyboard layout (incl. French AZERTY), language, display |
  | Welcome | tips on first start (`kiwi-welcome`) |
- **Command line**: `kiwi-info` (version, RAM, disk + an ASCII kiwi),
  `kiwi-extras` (install optional tools such as `jq`, `micro`, `ncdu`),
  `ping`, `curl`, `wget`, `nano`, `htop`, `sudo`.
- **Networking**: DHCP on every wired interface out of the box (VirtualBox NAT,
  QEMU user networking).
- **VirtualBox integration**: VMSVGA graphics (vmwgfx), mouse integration,
  automatic screen resize with the VM window, shared clipboard (VirtualBox
  Guest Additions 7.2 tools, Wayland-aware).

## Download

1. Go to the [**Releases**](../../releases) page of this repository.
2. Download `kiwios-<version>-x86_64.iso` (and optionally the `.sha256` file).
3. Optional – verify the download:
   ```sh
   sha256sum -c kiwios-<version>-x86_64.iso.sha256
   ```

Every pull request and manual workflow run also produces the ISO as a
workflow artifact (Actions tab → run → *Artifacts*).

## Run in VirtualBox (step by step)

Tested with VirtualBox 7.x.

1. **New VM**: click **New**.
   - Name: `Kiwi OS`
   - ISO Image: select the downloaded `kiwios-<version>-x86_64.iso`
   - Type: **Linux** — Version: **Other Linux (64-bit)**
   - Tick **Skip Unattended Installation** if it is offered.
2. **Hardware**: Base memory **1024 MB** (512 MB works too), Processors **1–2**.
   _Enable EFI_ is **optional** — Kiwi OS boots with BIOS and with EFI.
3. **Hard disk**: choose **Do Not Add a Virtual Hard Disk** (Kiwi OS is a live system).
4. Click **Finish**, then open **Settings**:
   - **Display → Screen**: Graphics Controller **VMSVGA**, Video Memory **32 MB or more**.
     Leave *Enable 3D Acceleration* off.
   - **Network → Adapter 1**: Attached to **NAT** (default).
   - **General → Advanced**: Shared Clipboard **Bidirectional** (optional).
5. **Start** the VM. Press **Enter** at the Kiwi boot menu (or wait 4 s);
   choose the *Français* entry for a French AZERTY keyboard.
6. The desktop starts automatically. Resize the VM window: the screen follows.

Troubleshooting: if the screen stays black, choose
*Advanced options → Safe graphics*. See [docs/VIRTUALBOX.md](docs/VIRTUALBOX.md).

### Run in QEMU

```sh
qemu-system-x86_64 -enable-kvm -m 1024 -cdrom kiwios-<version>-x86_64.iso \
  -device virtio-vga -display gtk -nic user,model=virtio-net-pci
# UEFI: add  -bios /usr/share/ovmf/OVMF.fd
```

Or from a build tree: `make qemu` / `make qemu-uefi`.

### Write to a USB stick

The ISO is hybrid, so it can be written directly (this erases the stick):
`sudo dd if=kiwios-<version>-x86_64.iso of=/dev/sdX bs=4M status=progress conv=fsync`.

## Build it yourself

You need a Linux machine (Debian/Ubuntu shown), ~30 GB of free disk and 1–3 hours
for the first build (later builds reuse the download cache and ccache).

```sh
sudo apt-get install -y build-essential bc cpio rsync unzip file wget git python3 \
     grub-common grub-pc-bin grub-efi-amd64-bin xorriso mtools \
     qemu-system-x86 ovmf          # QEMU/OVMF only for testing
git clone https://github.com/PlumedeParis/KiwiOS.git
cd KiwiOS
make iso          # -> out/kiwios.iso (+ .sha256)
make test         # optional: headless QEMU boot tests (BIOS, UEFI, 512 MB)
make qemu         # optional: try it in a QEMU window
```

`make iso` fetches the pinned Buildroot release into `./buildroot`, builds in
`./build` and caches downloads in `./dl`. Other useful targets:
`make menuconfig`, `make linux-menuconfig`, `make savedefconfig`,
`make br-<pkg>-rebuild`, `make artwork` (re-render the PNGs from the SVGs),
`make clean`.

### Releases (CI)

`.github/workflows/build.yml` builds the ISO on every pull request, on manual
dispatch and on every `v*` tag, boots it headless in QEMU (BIOS, UEFI and
512 MB) and fails if the serial console does not report
`KIWIOS-BOOT-OK`, `KIWIOS-NET-OK` and `KIWIOS-DESKTOP-OK`.
On a tag the ISO is attached to a GitHub Release:

```sh
git tag v1.0.0
git push origin v1.0.0
```

The ISO is never committed to git (GitHub's 100 MB file limit) — it only
lives in Releases and workflow artifacts.

## Repository layout

```
Makefile                    one-command build: make iso
VERSION                     Kiwi OS version
buildroot-external/         Buildroot BR2_EXTERNAL tree
  configs/kiwios_defconfig  the system configuration
  board/kiwios/             kernel fragment, initramfs, GRUB menu/theme, post-build/post-image
  overlay/                  files copied into the root filesystem (init scripts, session, configs)
  package/                  custom packages: labwc, waybar, fuzzel, gtk-layer-shell, libsfdo,
                            vbox-guest-utils, kiwi-apps (Python/GTK3 apps)
artwork/                    SVG sources: logo, wallpaper, splash, GRUB background, icons
scripts/                    fetch Buildroot, check deps, render artwork, QEMU run/test
docs/                       plan, architecture, VirtualBox notes
.github/workflows/          CI build + boot test + release
```

More details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) ·
[docs/PLAN.md](docs/PLAN.md) · [docs/VIRTUALBOX.md](docs/VIRTUALBOX.md)

## Default account

The desktop logs in automatically as user **kiwi** (password `kiwi`, which has
password-less `sudo`). `root` has no password on the console. This is a live
system: everything you change is lost at reboot.

## License

Kiwi OS build scripts, apps and artwork: MIT (see [LICENSE](LICENSE)).
The ISO contains third-party software under its own licenses (GPL, LGPL, MIT, …);
Buildroot can produce the full list with `make br-legal-info`.
