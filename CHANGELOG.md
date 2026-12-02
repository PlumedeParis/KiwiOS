# Changelog

All notable changes to Kiwi OS are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow
[Semantic Versioning](https://semver.org/).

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
