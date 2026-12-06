# Changelog

All notable changes to Kiwi OS are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow
[Semantic Versioning](https://semver.org/).

## [2.10.1] - 2026-12-06

### Fixed
- **The Control Center did not appear** when opened from the top bar in
  2.10.0. Its fade-in started fully see-through, and the window manager does
  not redraw a window that shows nothing, so it stayed invisible. The fade
  now starts at 5 % and finishes normally.

## [2.10.0] - 2026-12-05

Polish: a Notification Center, smoother details everywhere, and fixes.

### Added
- **Notification Center** in the Control Center: your recent notifications
  (app icon, title, text). Close one with its ×, or all of them with
  **Clear**.
- **Battery** in the Control Center on laptops: charge, and time left or
  "Charging".
- **A soft sound for notifications** (off in Do Not Disturb, and when system
  sounds are turned off in Settings > Sound).
- **Settings search**: type in the box at the top of the sidebar (or just
  start typing) to see only the pages that talk about it, for example
  "volume" or "fond d'écran". Accents do not matter.
- **Wallpaper crossfade**: a new wallpaper fades in over the old one, and
  at login the wallpaper fades in from black. *Reduce motion* turns it off.
- **Dock**: drag a kept app along the Dock to change the order.
- Smoother buttons, switches, check boxes, sliders and text fields in every
  app: colours and focus rings change gently (140–180 ms) instead of
  jumping. Scroll bars are a thin line until the mouse comes near.

### Fixed
- **The desktop disappeared after the second appearance change** in a
  session (style, accent or wallpaper): its icons and widgets were gone
  until the next login.
- **The top bar could be missing after login** on slow computers: it was
  stopped by a refresh signal sent while it was still starting. Plugins now
  wait until the bar is ready, and the bar comes back by itself if it stops.
- Changing the wallpaper no longer shows a black screen for a moment.
- The High Contrast theme had three invalid lines (window shadows).

## [2.9.0] - 2026-12-05

Real full screen, and a steady mouse in games.

### Added
- **Real full screen**: the green window button (and F11, or Super+F) now
  makes the window fill the whole screen, with no top bar, no Dock and no
  title bar. Press F11 again, or use the green button, to come back. A short
  note at the top of the screen says how to leave full screen. Double-click a
  title bar to make a window as big as possible (the old green button).
- In full screen, **the Dock hides**. Touch the bottom of the screen with the
  mouse to bring it back; it slides away again when the mouse leaves.
- In full screen, Kiwi apps (Files, Settings, Store, Text Editor...) keep
  their buttons: touch the top of the screen and the title bar slides down.
- Dock menu: **Enter Full Screen** / **Exit Full Screen** for the app's window.

### Fixed
- **Games: the camera no longer keeps turning.** When a game locks the mouse
  (first-person games, Windows games), a small move of the mouse now gives
  the same small turn, and the camera stops when the mouse stops. This was
  wrong with tablet-like mice, which most virtual machines use. Games that
  keep the mouse inside their window (confined) now also keep it there when
  the Dock is above the game.
- **Launchpad**: clicking an app in the search results opens it (the click
  was sometimes lost), and the results stay centred.
- After a full-screen panel closes (Launchpad, Control Center), the next
  click works even if the mouse did not move.
- A second click on an app that is still starting no longer opens it twice
  or hides the window that just appeared.
- Game mode turns on only for games, not for every app in full screen (a
  terminal or a document in full screen no longer uses more battery).
- The VPN panel closes when you click somewhere else.

## [2.8.0] - 2026-12-05

### Added
- **VPN** plugin (Kiwi Store, Plugins tab): a free VPN with no account,
  no ads and no logs, by Riseup, a non-profit collective. A shield in the
  top bar shows whether it is on; click it for the panel (on/off,
  location, turn on at login), right-click to turn it on or off at once.
  The key is anonymous, the server's identity is checked, and DNS goes
  only through the VPN while it is on. Less than 1 MB to download.
- Top-bar icons for plugins: `shield` and `shield-check`.

### Fixed
- A live plugin button (Network Usage, VPN) no longer leaves a process
  running after you log out or the top bar reloads.

## [2.7.0] - 2026-12-05

Window animations, and a faster system.

### Added
- **Window animations**: windows fade in when they open, fade and shrink
  slightly when they close, and fly into their own Dock icon when you
  minimise them (and fade back in when you bring them back). They are short
  (0.16 to 0.24 s) and use no extra memory once finished. Full-screen
  windows and *Reduce motion* (Settings) turn them off. This needs a
  small change to labwc, the window manager; the image builds it from
  Debian's labwc source (see `debian/labwc/`).

### Changed
- Kiwi apps open faster: their code is compiled once when the system is
  built, instead of at every start.
- The kernel runs with full preemption (`preempt=full`): the desktop,
  sound and games get the processor as soon as they need it, which keeps
  things smooth while something else is busy.
- The Wi-Fi service no longer starts at every boot (a virtual machine has
  no Wi-Fi); it still starts on its own if ever needed.

## [2.6.0] - 2026-12-04

Smoother, lighter and better for games.

### Added
- Kiwi Store: a **Stop** button while an app, a plugin or the updates
  download. Stopping is immediate while downloading and leaves nothing
  behind; if packages are already being installed, the Store finishes that
  safely first (it never interrupts it, which could break the system). A
  waiting job can be stopped too.
- Game mode: when a full-screen game is in front, the Dock turns on
  GameMode (Feral Interactive): full processor speed and no split-lock
  slowdown until the game leaves full screen. Full-screen browsers and video
  players don't count, to save battery. A polkit rule lets only the person
  at the computer change these two settings.
- Full-screen games get variable refresh rate (adaptive sync) and, when
  they ask for it, tearing (lowest input lag).

### Changed
- Removing an app is about twice as fast: the Store shows it as removed as
  soon as the app is gone, and cleans up unneeded libraries or runtimes in
  the background (the next job waits for it).

### Fixed
- Kiwi Store: a removal no longer shows "Installing…" while it runs.
- Apps' requests (open a file, share the screen, dark mode) go straight to
  the right portal, without warnings in the log.
- A duplicate French translation in the Kiwi Store.

## [2.5.1] - 2026-12-04

### Fixed
- The mouse and windows no longer stutter for a few minutes while
  automatic updates run in the background (worst in a virtual machine).
  Background maintenance (updates, disk trim, package backups) now runs in
  a low-priority group: about 1 % of the processor while you use the
  computer, all of it when the computer is idle.

## [2.5.0] - 2026-12-04

Three new plugins in the Kiwi Store.

### Added
- Quick Translate plugin: translate between English and French without
  internet. Select text in any app and click the button, or type in the
  panel; it guesses the language, translates as you type, and has Copy,
  Paste and swap buttons. About 160 MB to download (CTranslate2 engine and
  OPUS-MT models); your text never leaves the computer.
- Speed Test plugin: download, upload and ping, with a verdict in plain
  words ("Good: HD video and video calls work well"). Uses Cloudflare's
  speed test servers; a test stops after about 8 seconds per direction and
  uses at most 250 MB of data. The last result shows when you hover over
  the button.
- Network Usage plugin: your download and upload speed, live in the top
  bar, and how much was received and sent since start-up.
- Plugins can now "stream" their button (a live value without running a
  command every second); see docs/PLUGINS.md.

### Fixed
- Kiwi AI: clicking its button a second time now hides the panel (it only
  worked once).
- Your own plugins: scripts in a `.kiwiplugin` file keep their
  "executable" permission.
- Kiwi Store: plugin downloads work with servers that refuse unknown
  programs (the Store now names itself).
- Kiwi Store: without internet, installing an app or a plugin now says
  "Check your internet connection" instead of "Unable to locate package".
  If the package lists are just old, the Store refreshes them and tries
  again.

## [2.4.0] - 2026-12-04

Plugins: small add-ons with a button in the top bar. Two official ones to
start with, a private AI assistant and a screen recorder. Nothing is
installed until you choose it.

### Added
- Plugins: a new Plugins tab in the Kiwi Store. Each plugin adds a button
  to the top bar (left of the keyboard layout). Removing a plugin gives all
  its space back.
- Kiwi AI plugin: a private assistant that runs on your computer, even
  offline. Pick its size when installing: Small (Qwen3.5 2B, about 1.4 GB,
  for 4 GB of memory) or Large (Qwen3.5 4B, about 3.1 GB, for 8 GB).
  "Change Model…" switches later and deletes the other one. It answers
  questions about Kiwi OS and anything else, finds files and reads system
  information (memory, disk, battery). It can also open apps and files,
  change the style, volume or wallpaper, take a screenshot and open
  Settings, but only after you click Allow. The model is loaded when you
  open the panel and unloaded 10 minutes after you close it.
- Screen Recorder plugin (about 30 MB): record the full screen or an area,
  with or without sound. The button turns red with a timer while
  recording; click it to stop. Videos go to your Videos folder.
- Your own plugins: double-click a `.kiwiplugin` file, or use
  Plugins > Install from File… in the Store. Kiwi OS warns first that a
  plugin can run programs as you. How to make one:
  [docs/PLUGINS.md](docs/PLUGINS.md).
- 24 new icons in the Kiwi Icons font for plugin buttons.

## [2.3.0] - 2026-12-04

A real desktop with widgets, four new 4K wallpapers, a guided tour and
Windows programs.

### Added
- Desktop: the files, folders and apps in your Desktop folder show up as
  icons, with the Trash at the top right. Double-click to open, drag to move,
  drop files on a folder or on the Trash, F2 renames, Delete moves to the
  Trash, Shift+Delete deletes for good. Right-click the desktop for New
  Folder, New Text Document, Clean Up and more. Add an app from Launchpad
  (right-click > Add to Desktop).
- Widgets: Clock, Calendar, Notes and System Monitor. Right-click the
  desktop > Add Widget, drag them where you like, right-click to remove.
  Both icons and widgets can be turned off in Settings > Desktop & Dock.
- Trash: deleted files are kept in the Trash until you empty it; emptying
  it (from the desktop, the Dock or Files) deletes them for good.
- Four 4K wallpapers: Cosmic Cliffs (James Webb Space Telescope), Milky Way
  (ESO, Chile), Aurora and Lagoon (both photographed from the International
  Space Station). The 4K version is used only on screens wider than
  2560 pixels; smaller screens get a 1080p copy.
- Kiwi Tour: a one-minute guided tour that lights up each part of the
  screen. It starts at the first login and is in Launchpad and in the
  desktop's right-click menu.
- Windows programs: double-click an .exe or .msi file to run it. The first
  time, Kiwi OS offers to install "Windows App Support" (Wine 11 from
  Flathub, about 130 MB to download). Installed Windows programs get an
  entry in Launchpad, and a desktop icon when their installer makes one.
  The "Windows Programs" app opens a program, uninstalls one, adds .NET
  support or opens Wine settings.

### Changed
- Wine is not part of the system image: it is only downloaded when you
  need it, and its optional .NET (Mono) and web (Gecko) parts, about 450 MB,
  are skipped unless you ask for them.
- The Dock tells the tour where it is (a small file in the session's
  runtime folder).

## [2.2.0] - 2026-12-04

More apps and games in the Kiwi Store, and a faster, smoother system.

### Added
- Kiwi Store: 44 new apps and games (68 in total) and a new Learning
  category.
  - Internet: Signal, Brave, Zoom, Slack.
  - Music & Video: FreeTube, OBS Studio, Rhythmbox, Shortwave, HandBrake.
  - Graphics: Shotwell, Pinta.
  - Office: ONLYOFFICE, Obsidian, Foliate.
  - Learning: GCompris, Tux Paint, Stellarium, KTouch, Anki, GeoGebra.
  - Development: Thonny, Geany, Godot Engine.
  - Utilities: KeePassXC, Bitwarden, Disk Usage Analyzer, BleachBit.
  - Games: SuperTux, SuperTuxKart, Luanti, Battle for Wesnoth, OpenTTD,
    Hedgewars, Frozen Bubble, Pingus, Neverball, Chess (with the Stockfish
    engine), Sudoku, Quadrapassel, Teeworlds, Mindustry, OpenRA, Shattered
    Pixel Dungeon, Pixel Wheels.
- Kiwi Store: category buttons (All, Internet, Music & Video...) and apps in
  two columns.

### Changed
- Performance: swap in compressed memory is used earlier and read faster;
  big file copies no longer freeze the desktop; folder information stays
  cached longer.
- earlyoom closes the biggest app or web tab when memory is about to run
  out, instead of letting the whole desktop freeze.
- Startup: update checks and the package-list backup no longer run while
  the computer starts; the "wait for network" and LVM disk-check services
  are turned off.
- Shutdown never waits more than 15 seconds for a stuck program.
- The system log is limited to 64 MB.
- Firefox unloads unused tabs when memory is low, uses 4 content processes
  and saves the session less often.
- Top bar: the network icon follows network changes as they happen, instead
  of running a script every 5 seconds; the volume fallback check runs every
  minute instead of every 30 seconds.
- The Kiwi apps are compiled ahead of time, so they open faster.
- New installs mount the disk with `noatime` (fewer writes).
- Kiwi Store: several GNOME apps and games (Mines, Solitaire, File Roller...)
  are installed without optional extras they do not need; Mines now takes
  34 MB instead of about 600 MB. Download sizes shown in the Store were
  measured again.

### Fixed
- Dock: games whose window does not name its app (Java games such as Pixel
  Wheels) now show their own icon instead of a generic one.

## [2.1.0] - 2026-12-03

Kiwi OS 2 gets a new "glass" desktop, inspired by modern desktop systems but
with its own design (no third-party logos, fonts or wallpapers). Everything
that worked before still works. Kiwi OS Lite keeps its taskbar, and also
gets the new app icons, the Trash in Files and the `kiwi-autoresize` fix.

### Added
- Top bar: Kiwi menu (About This Kiwi, System Settings, Kiwi Store, Activity
  Monitor, Restart, Shut Down, Lock Screen, Log Out), the name of the active
  app, keyboard, network, volume, Control Center and the clock.
- Dock: floating glass Dock with magnification, a dot under open apps, click
  to open, hide or bring back an app, a bounce when an app starts, tooltips,
  right-click menu (windows, Keep in Dock, Quit) and a Trash that shows when
  it is full. Size, position (bottom, left, right) and magnification in
  Settings → Desktop & Dock.
- Launchpad: every app in a big grid, with search (Windows key or
  Windows+Space).
- Control Center (Windows+A): network on/off, Do Not Disturb, Dark/Light,
  screenshot, volume, brightness on laptops, lock, appearance, settings.
- Notifications (mako) in the same glass style, with Do Not Disturb.
- Trash in Files: deleting moves files to the Trash; restore them, delete
  them for good or empty the Trash. Shift+Delete still deletes at once.
- Settings → Desktop & Dock (size, position, magnification, Reduce motion)
  and Settings → Notifications (Do Not Disturb).
- Windows: rounded corners, soft shadows and red/yellow/green buttons on the
  left, for both the window frames and the Kiwi apps.
- Colourful app icons and a new Flow wallpaper (dark and light).
- Automatic graphics choice: the desktop uses the GPU when the virtual machine
  really has 3D acceleration, and software drawing otherwise; if the GPU mode
  fails to start, it falls back by itself.
- Kiwi Store: checks free disk space before installing or updating, explains
  "disk full" errors, and warns before installing a game that needs 3D
  acceleration when it is turned off.
- docs/INSTALL.md: a "Best performance" guide, with VirtualBox's French names.

### Changed
- Kiwi Store: Speed Dreams is no longer offered (it crashes in most virtual
  machines). If it is installed, it stays in the Installed tab so you can
  remove it.

### Fixed
- The Kiwi apps now use the Kiwi theme in Kiwi OS 2 (GTK 3 read its theme
  from GSettings, which was left on Adwaita).
- `kiwi-autoresize` no longer keeps running after logging out (each login
  added another copy).
- The window switcher (Alt+Tab) no longer logs an error about an unknown
  field on labwc 0.8.

## [2.0.0] - 2026-12-02

Kiwi OS 2 is a new edition based on Debian 13 "trixie" that installs on a
(virtual) hard disk and works like a full operating system. Kiwi OS Lite, the
small live system, continues alongside it.

### Added
- Installer: boot the ISO, choose the language and the disk, click Install.
  It partitions the disk (GPT), copies the system and sets up start-up for
  both BIOS and UEFI. The disc's boot menu then starts the installed system by
  itself, so the disc can stay in the drive.
- First start, like a new PC: language, keyboard layout (applied at once),
  time zone, then your account (name, user name, password, computer name) and
  automatic security updates.
- Login screen with your account and password; Restart and Shut down.
- Firefox (ESR) as the web browser: DuckDuckGo, uBlock Origin, strict
  tracking protection, no telemetry or sponsored content, the Kiwi start page.
- Kiwi Store: 25 apps in 7 categories from Debian and Flathub, with Install,
  Open and Remove buttons, progress, an Installed tab and an Updates tab that
  installs all updates. Only administrators can install apps.
- Automatic security updates (unattended-upgrades).
- `make full` builds the Kiwi OS 2 ISO.
- Store games, all free: Freedoom (the Doom engine with free levels, played
  with Crispy Doom), Trigger Rally, Speed Dreams and 2048.
  Useful extras: Drawing (simple paint) and Xournal++ (notes, PDF signing).

### Changed
- Settings → About shows where Kiwi OS runs from (hard disk or installation
  disc).
- GTK 4 apps follow the Dark/Light style and the accent colour.

## [1.2.0] - 2026-12-02

### Added
- Windows-style taskbar at the bottom: Start button, pinned apps (Files, Web
  Browser, Terminal, Text Editor, Settings), open windows, keyboard layout,
  network, volume and a two-line clock.
- Start menu (Super key or Start button): search, all apps in a grid, and
  Lock, Log out, Restart and Shut down.
- Accent colours: Blue, Teal, Purple, Pink, Orange, Green and Graphite, in
  Settings → Appearance (all checked for WCAG AA contrast).
- Your own wallpaper: "Add Picture…" in Settings and "Set as Wallpaper" in the
  Image Viewer.
- Private Browsing: a browser window whose history, cookies and cache are
  deleted when it closes.
- Screenshots with the Print Screen key (or Super+Shift+S), saved to Pictures
  with a short notice to open the picture.

### Changed
- The browser searches with DuckDuckGo (also from the address bar), blocks ads
  and sends "Do Not Track". Its start page follows the Light/Dark style and the
  language.
- The first-run network screen checks again on its own and explains that a
  virtual machine uses the computer's internet connection as a wired network.

### Fixed
- The desktop sometimes did not start (black screen, about one boot in
  fifteen): device setup at boot could miss events, leaving the screen and
  input devices inaccessible to the session.

### Removed
- The top panel (replaced by the taskbar) and the fuzzel application list as
  the main launcher (replaced by the Start menu).

## [1.1.0] - 2026-12-02

A complete design pass. Kiwi OS now has a calm, consistent look built from
one set of design tokens.

### Added
- Design system: `docs/DESIGN.md` and `design/tokens.json` (colours, type,
  spacing, radii, motion). `make theme` generates every theme file from the
  tokens and checks WCAG AA contrast.
- New identity: geometric "K" monogram and "Kiwi OS" wordmark (Inter, outlined).
- Six original wallpapers (Slate, Contour, Grid, Arcs, Dune, Prism), each in
  dark and light, 1080p and 4K.
- Inter (interface) and JetBrains Mono (terminal) fonts.
- Appearance styles: Dark (default), Light and High contrast, switchable in
  Settings; a "Start with high contrast" boot option.
- First-run setup: language, keyboard layout, network, done.
- Login screen (shown after logging out) and lock screen (Super+L).
- Sound: HD Audio and AC'97 drivers, a volume control in the panel, four short
  system sounds with an on/off switch in Settings.
- Settings pages for Appearance, Network and Sound.
- NetSurf start page and sensible browser defaults.
- `CREDITS.md` with all asset licences, and this changelog.

### Changed
- GRUB menu: minimal dark theme with the logo, clearer entry names.
- Boot splash: logo and a thin progress line. No text on screen during a
  normal boot ("Start and show boot messages" keeps the verbose output).
- Panel moved to the top: Applications, window list, clock, keyboard layout,
  network, volume and power.
- Window frames, menus, launcher and terminal restyled with the new palette.
- All apps reworded in plain English and French; consistent names and icons
  in the application menu.
- `kiwi-info` shows a clean summary (version, kernel, memory, disk, CPU,
  network, uptime) without ASCII art.
- Shell prompt uses the palette (muted user and host, accent directory).

### Removed
- The fruit-themed logo, wallpaper, colours and icons.
- The Welcome window (replaced by the first-run setup) and the duplicate
  "Process Viewer" menu entry.
- Font Awesome (replaced by a small subset of Lucide icons).

## [1.0.0] - 2026-12-01

### Added
- First release: Buildroot-based live system with labwc, Waybar, foot,
  NetSurf and the Kiwi apps; hybrid BIOS/UEFI ISO; QEMU boot tests in CI.
