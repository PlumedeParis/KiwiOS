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

## Kiwi OS 2 (Debian edition)

Everything above describes Kiwi OS Lite. Kiwi OS 2 reuses its desktop (labwc,
Waybar, the Kiwi apps and themes) on a Debian 13 base with systemd.

### Build (`debian/build.sh`)

1. `mmdebstrap` creates a minimal Debian trixie system (`build-debian/base.tar`).
2. `debian/customize.sh` runs inside it: installs `debian/packages.list` and
   the VirtualBox guest tools (Debian fasttrack), adds the Kiwi files, enables
   the services, sets up Firefox policies, Flathub and the boot splash.
3. The system is compressed into `live/filesystem.squashfs`; `grub-mkrescue`
   makes a hybrid BIOS/UEFI ISO with the menu in `debian/grub/grub.cfg`.

### Start-up

| Situation | What `greetd` shows (`/usr/libexec/kiwi/greeter-session`) |
|---|---|
| Running from the ISO (`/run/live/medium`) | the installer, as root through `sudo` |
| Installed, no account yet | the first-start setup (`kiwi-oobe`) |
| Installed, account created | the login screen (`kiwi-greeter`) |

Each runs full screen in `cage` as the `_greetd` user. After a successful
login, `greetd` starts `kiwi-session` (labwc) for the user.

The ISO's boot menu looks for `/etc/kiwi/installed` on every disk; when it
finds an installed system, its first entry starts it (after 4 seconds).

### Privileges

The screens and the Store run as normal users. Three small root helpers do the
privileged work, each allowed by `/etc/sudoers.d/kiwi` and each validating its
input:

| Helper | Who may run it | What it does |
|---|---|---|
| `installer-session` | `_greetd`, only from the ISO | runs the installer (`kiwi_install.py`) |
| `oobe-helper` | `_greetd` | sets the keyboard; creates the first account, once |
| `store-helper` | members of `sudo` (administrators) | installs or removes apps from the catalogue only; installs updates |

### Installer (`kiwi_install.py`)

GPT with a 1 MiB BIOS boot partition, a 512 MiB EFI system partition and an
ext4 root; `unsquashfs` of the live system; `fstab` by UUID; live packages
removed; `grub-install` for i386-pc and x86_64-efi (the removable path, so it
starts without NVRAM entries); `update-grub`.

### Kiwi Store

`/usr/share/kiwi/store/catalog.json` lists the apps (id, name, category,
source, Debian packages or Flatpak ref, size, descriptions in English and
French); icons are in `/usr/share/kiwi/store/icons`. `store-helper` prints
`PROGRESS`, `STATUS` and `ERROR` lines that the Store turns into progress bars.
A Flathub entry may name a `branch` and `mask` patterns (refs Flatpak must
never install, even as related refs in later updates).

### Stopping and removing in the Kiwi Store (2.6)

The Store starts `store-helper` with a pipe on stdin and writes `cancel` to
stop. The helper reports `CANCEL on|off`: on while downloading (its own
downloads, `apt-get update`, apt before dpkg starts, Flatpak), off while
dpkg changes the system, which is never interrupted: the helper stops at
the next safe point instead. A stopped job prints `CANCELLED` and exits
with code 3; a new plugin's folder is deleted and the packages it added are
marked automatic. A removal prints `DONE` as soon as the app is gone and
then runs `apt-get autoremove` or `flatpak uninstall --unused` still
holding the helper's lock.

### Game mode (2.6)

`kiwi-dock` sees every window's state through wlr-foreign-toplevel. While
the active window is full screen and is a game (an app in the `Game`
category, a Windows program, or a program without a menu entry; never a
browser or video player), it registers itself with GameMode (`com.feralinteractive.GameMode`
`RegisterGame`). `/etc/gamemode.ini` asks only for the performance governor
and `split_lock_mitigate=0`; `/etc/polkit-1/rules.d/50-kiwi-gamemode.rules`
allows those two helpers (through pkexec) for active local sessions only.
labwc's `adaptiveSync` and `allowTearing` are set to `fullscreen`.

### Window animations (2.7)

Debian's labwc 0.8.3 has no window animations, so Kiwi OS 2 rebuilds it:
`debian/labwc/build-labwc.sh` (run by `customize.sh`) downloads Debian's
source (checked with SHA-256), adds `animation.c`/`animation.h` and the
small hook patch `kiwi-window-animations.patch`, builds with meson, and
installs the result as `/usr/bin/labwc` (Debian's binary is kept as
`/usr/bin/labwc.debian` with `dpkg-divert`, so package updates never
overwrite it). The build tools are removed again afterwards.

All animations work on wlroots' scene graph, so they cost no extra
rendering passes:

* **Open**: `view_impl_map` → the window's buffers and rects fade from 0 to
  full opacity (170 ms, ease-out).
* **Close / minimise**: just before labwc hides the window
  (`xdg_toplevel_view_unmap`, `xwayland_view_unmap`), the window's scene
  nodes are copied into `anim_tree` (above always-on-top windows, below
  the top bar and the Dock). The copies hold a lock on the window's last
  buffers, so they stay visible after the app has gone. Close: fade and
  shrink by 8 % (160 ms). Minimise (`view->minimized` is already set): scale
  down to icon size while flying to the window's Dock icon (240 ms). The
  Dock writes each window's icon position to
  `$XDG_RUNTIME_DIR/kiwi-dock-icons` (`app_id<TAB>x<TAB>y`); without a
  match, the window flies to the bottom middle of the screen.
* A timer ticks every 8 ms only while an animation runs. Full-screen
  windows and `KIWI_MOTION=reduced` skip them.

### Full screen (2.9)

* `rc.xml`: the green title-bar button (`Maximize` context), F11 and
  Super+F run `ToggleFullscreen`; a double-click on the title maximises.
  labwc hides the TOP layer (top bar) while a full-screen window is in front.
* Kiwi apps draw their own title bar (GtkHeaderBar). `kiwi_common.run_app`
  (Kiwi OS 2 only) replaces GTK's maximise button with a green button that
  calls `fullscreen()`. In full screen GTK hides the title bar; the app's
  content is put in a `GtkOverlay` with the header bar in a `GtkRevealer`
  that slides down while the pointer touches the top edge. (The title bar is
  swapped for an empty box, never `None`: that would recreate the window.)
* `kiwi-dock`: when the active window is full screen it moves to the
  OVERLAY layer, slides out of sight, and keeps only a 2-pixel input strip
  along the screen edge. Touching it (enter or motion) slides the Dock back;
  700 ms after the pointer leaves (and no menu is open) it hides again. The
  exclusive zone does not change, so windows never move. A small OVERLAY
  note ("Press F11 to exit full screen") shows once per window, 2.6 s.
  The Dock menu's *Enter/Exit Full Screen* uses wlr-foreign-toplevel
  `set_fullscreen`/`unset_fullscreen`.

### Mouse in games (2.9)

`kiwi-window-animations.patch` also changes labwc's `src/input/cursor.c`:

* While the pointer is **locked** (pointer-constraints), labwc measured the
  relative motion of absolute devices (tablets, most virtual machines) from
  the frozen cursor, so every small move became a large one and the camera
  kept turning. It is now measured from the device's previous position.
* While the pointer is **confined**, the motion goes on to the confined
  surface even where a layer surface (the Dock) is above it, and confining
  uses the surface's own coordinates (not the window's, which differ with
  borders or for unmanaged X11 windows).
* A new constraint is also activated when its surface has the keyboard focus
  without being the active window.
* `layers.c`: when a layer surface unmaps, labwc updates the pointer focus,
  so the next click reaches the window below even without moving the mouse.

### Polish (2.10)

* **Motion**: `scripts/gen-theme.py` gives every GTK control the same
  timing (140 ms colours, 160–180 ms shadows and switches, one easing curve
  `cubic-bezier(0.2, 0, 0, 1)`). GTK turns all CSS transitions off when
  `gtk-enable-animations=false`, which *Reduce motion* sets. Menus and
  panels use 180 ms, windows 250–300 ms (labwc patch).
* **Notification Center**: `kiwi-control` reads mako's D-Bus interface
  (`fr.emersion.Mako.ListNotifications` / `ListHistory`, which include the
  body text). mako keeps up to 30 notifications (`max-history`); it cannot
  forget one, so the ones the person closes are remembered in
  `$XDG_RUNTIME_DIR/kiwi-notifications-cleared` together with mako's pid
  (ids start again from 1 when mako restarts).
* **Notification sound**: mako `on-notify=exec kiwi-sound play notify`,
  and `on-notify=none` in the `do-not-disturb` mode. `kiwi-sound` skips it
  when system sounds are off or the output is muted.
* **Battery**: UPower's `DisplayDevice` (only when `IsPresent` and of the
  battery type), read once when the panel opens.
* **Wallpaper crossfade**: `kiwi-desktop` owns the wallpaper change. It
  opens a temporary window on the *background* layer (so it stays below the
  icons) showing the old picture, fades to the new one in 450 ms, then
  `kiwi-appearance swap-wallpaper` starts the new swaybg on top (same
  picture) and stops the old one 2 seconds later; the window is then
  destroyed. At login the same window fades from black. Nothing runs
  between changes. `kiwi-appearance` does the plain swap itself when the
  desktop is not running; autostart starts swaybg after 8 seconds if the
  desktop did not.
* **Top bar**: waybar ends if it gets a signal (`USR2`, `RTMIN+n`) before
  it installs its handlers. `kiwi-plugins` now checks `SigCgt` in
  `/proc/PID/status` first, and autostart restarts waybar (up to 5 times,
  only while the Wayland socket exists). Its output is in
  `$XDG_RUNTIME_DIR/waybar.log`.
* **Settings search** (not in Lite): every page's text (labels, combo box
  items) is collected the first time you search; pages that do not contain
  all the typed words are hidden from the sidebar.

### Faster app starts (2.7)

Python keeps compiled bytecode (`__pycache__`) only for imported modules,
not for the script it runs. `customize.sh` moves every Python program in
`/usr/bin/kiwi-*` and `/usr/libexec/kiwi/` to `/usr/lib/kiwi/apps/<name>.py`,
compiles it, and leaves a 5-line starter that calls
`runpy.run_module(<name>, run_name="__main__")` (which uses the compiled
copy). `sys.argv[0]` and the process name stay the same. The kernel
command line adds `preempt=full`.

### Background maintenance (2.5.1)

`apt-daily`, `apt-daily-upgrade`, `dpkg-db-backup` and `fstrim` run in
`maintenance.slice` (`CPUWeight=1`, `IOWeight=1`, next to `user.slice` and
`system.slice`) with `Nice=19`. While the desktop is busy they get about 1 %
of the processor, and all of it when the computer is idle. A weight on the
service alone is not enough: `system.slice` and `user.slice` share the
processor equally. The update timers also wait 15 and 25 minutes after boot.

### Plugins (2.4)

`kiwi-plugins` (as the user) finds installed plugins: official ones in
`/usr/share/kiwi/plugins/ID` once `/var/lib/kiwi/plugins/ID/installed.json`
exists, and the user's own in `~/.local/share/kiwi/plugins/ID`. The top bar's
config includes `$XDG_RUNTIME_DIR/kiwi-plugins-bar.json`, which `kiwi-plugins
bar` writes (a `group/kiwi-plugins` of `custom/plugin-ID` modules, one
real-time signal each from SIGRTMIN+11) before waybar starts at login and
again after every install or removal, then reloads waybar with SIGUSR2.

Official plugins are catalog entries under `"plugins"`. `store-helper
install-plugin ID [CHOICE]` installs their Debian packages
(`--no-install-recommends`, recorded as `added_packages`) and downloads their
files into `/var/lib/kiwi/plugins/ID` (checked with SHA-256, resumable
`.part` files; tarballs unpacked with only the listed `keep` globs).
`remove-plugin` deletes that folder, marks the added packages as automatic
and runs `apt autoremove`, so packages something else needs are kept.

Kiwi AI (`plugins/ai-assistant/kiwi-ai`) is a layer-shell panel. It starts
`llama-server --jinja --parallel 1 -c 6144` on a free 127.0.0.1 port when
opened and stops it 10 minutes after it was hidden. Chat goes through the
OpenAI-style `/v1/chat/completions` with streaming and tools; thinking is
off (`chat_template_kwargs`). Tools that only read (`find_files`,
`system_info`) run directly; every other tool shows an Allow / Don't Allow
card first. The Screen Recorder runs `wf-recorder` (plus `slurp` for an
area) and refreshes its button every second with `kiwi-plugins refresh`.

A `"stream": true` button runs `kiwi-plugins stream ID` as a continuous
waybar `exec` (no interval, `restart-interval` 10): it starts the plugin's
status command once and passes each line on with the `kiwi-plugin` class
(Network Usage reads `/proc/net/dev` every 2 seconds this way). Downloads
marked `"unpack": "zip"` (a Python wheel, an Argos model) are unpacked
with `strip` leading folders and `keep` globs; the Store sends the
User-Agent `KiwiOS-Store/<version>`. Quick Translate imports CTranslate2
from `/var/lib/kiwi/plugins/translate/engine` and reads the selection with
`wl-paste --primary` (data-control protocol: works before the panel has
keyboard focus).

### Windows programs (2.3)

`kiwi-windows-app` is the handler for `.exe`, `.msi`, `.lnk` and `.bat` files
(`org.kiwios.WindowsApps.desktop`). Wine is the Store entry
`windows-support`: `org.winehq.Wine//wow64-25.08` from Flathub, a 64-bit-only
build whose WoW64 mode runs 32-bit programs without i386 libraries (Debian's
own Wine would need the whole i386 architecture, well over 1 GB). Its Mono
and Gecko extensions are masked; the first start creates the prefix with
`WINEDLLOVERRIDES=mscoree,mshtml=` so Wine does not ask to download them, and
*Add .NET Support* runs `wineboot -u` for programs that need Mono.

A program runs with `flatpak run --command=wine --filesystem=<its folder>
org.winehq.Wine start /wait /unix FILE`; the handler then waits for
`wineserver -w` and runs `--sync`, which turns the Start menu shortcuts Wine
made inside the sandbox (`~/.var/app/org.winehq.Wine/data/applications/wine`)
into `~/.local/share/applications/kiwi-wine-*.desktop` entries that start
through Flatpak, and rewrites Wine's desktop icons the same way.

### Graphics

At each login `kiwi-session` runs `/usr/libexec/kiwi/gpu-check`, which asks
Mesa (through `ctypes` on libEGL/libGLESv2, without opening a window) for the
OpenGL ES renderer. A real GPU (VirtualBox *Enable 3D Acceleration*, VMware,
virgl) lets labwc and GTK 4 use it; software rendering (`llvmpipe`) or no
OpenGL ES at all means labwc draws with `pixman` and GTK 4 with cairo. If
labwc fails to start with the GPU, the session starts again in software mode
(the failed log is kept in `~/.cache/labwc-gpu.log`). Force a choice with
`/etc/kiwi/hardware-graphics` or `/etc/kiwi/software-graphics`.

### Desktop (2.1 "glass")

Kiwi OS 2 replaces the Lite taskbar with its own pieces, all in
`debian/overlay` (Lite is unchanged):

| Piece | Program | How |
|---|---|---|
| Top bar | Waybar (`/etc/xdg/waybar/config.jsonc`) | Kiwi menu button, active app name (`kiwi-pin active`, refreshed by signal 10 from the Dock), keyboard, network, volume, Control Center, clock |
| Dock | `kiwi-dock` (Python, GTK 3 + gtk-layer-shell, cairo) | Draws everything in one surface. The window list comes from the `wlr-foreign-toplevel-management` protocol through `kiwi_toplevel.py`, a tiny Wayland client driven by the GLib main loop (no polling). Animations run on a 16 ms timer only while something moves. Settings: `/usr/share/kiwi/dock.json`, then `~/.config/kiwi/dock.json`; `SIGUSR1` reloads them |
| Control Center, Kiwi menu | `kiwi-control`, `kiwi-control system` | Layer-shell overlay; network with `nmcli`, Do Not Disturb with `makoctl mode`, volume with `kiwi-volume`, power through the existing helpers |
| Launchpad | `kiwi-menu` | Full-screen grid of every app (`Gio.AppInfo`) with search; right-click to add to or remove from the Dock, or to add to the desktop |
| Desktop (2.3) | `kiwi-desktop` (GTK 3 + gtk-layer-shell, bottom layer, transparent over `swaybg`) | Icons for the Desktop folder (watched with `Gio.FileMonitor`) and the Trash (freedesktop `~/.local/share/Trash`, files moved with `Gio.File.trash`); widgets (Clock, Calendar, Notes, System Monitor). Positions and settings in `~/.config/kiwi/desktop.json`, notes in `~/.config/kiwi/notes/`; `SIGUSR1` reloads. Only the clock (once a minute) and a shown System Monitor (every 3 s) wake it up |
| Kiwi Tour (2.3) | `kiwi-tour` | Overlay-layer surface that dims the screen with a spotlight cut out (cairo even-odd fill). The Dock writes its geometry to `$XDG_RUNTIME_DIR/kiwi-dock.geom`. `--first-run` (from labwc's autostart) does nothing once `~/.config/kiwi/tour-done` exists |
| Notifications | `mako` | Styled from `design/tokens.json`; Do Not Disturb is a mako mode |
| Windows | labwc themes + GTK 3 theme | Rounded corners, shadows and traffic-light buttons (SVGs in `/usr/share/kiwi/theme/buttons`, linked into each labwc theme). GTK 3 apps get the same buttons in their header bars. `kiwi-appearance` sets the GTK theme through GSettings, which GTK 3 reads on Wayland |

There is no real background blur: labwc 0.8 and its software renderer cannot
blur what is behind a window. The glass look comes from translucent
surfaces, a light rim, soft shadows and a soft wallpaper. The panels fade
in with GTK CSS transitions, which follow *Reduce motion*
(`KIWI_MOTION=reduced` turns GTK animations off, makes the Dock's
magnification instant with no launch bounce, and turns off the window
animations below).
