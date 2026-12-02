# Kiwi OS design system

Kiwi OS should feel calm, quiet and dependable. The interface stays out of the
way: neutral surfaces, one accent colour, clear type, generous but consistent
spacing. When in doubt, remove rather than add.

## Principles

1. **Content first.** Chrome is neutral gray. Colour is reserved for meaning:
   focus, selection, the primary action, and status.
2. **One accent.** Blue is the only brand colour. It never decorates.
3. **Consistency over quantity.** Every surface uses the same tokens, radii and
   spacing. A new screen should be assembled from existing pieces.
4. **Plain language.** Short sentences, sentence case, no jokes, no emoji,
   no exclamation marks in system text.
5. **Light on resources.** No effects that cost memory or CPU on a 512 MB machine:
   no blur, no window animations, no drop shadows on the compositor.

## Design tokens

All colours, fonts, sizes and radii are defined once in
[`design/tokens.json`](../design/tokens.json). `make theme` turns them into every
theme file (GTK, labwc, Waybar, foot, fuzzel, GRUB, boot splash, shell prompt,
apps, artwork) and **fails if a text/background pair drops below WCAG AA**.
Never hard-code a colour elsewhere.

### Neutrals

| Token | Hex | Typical use |
|---|---|---|
| gray-950 | `#0F1114` | Panel (dark), deepest background |
| gray-900 | `#15181C` | Window background (dark) |
| gray-850 | `#1B1F24` | Sidebars, cards (dark) |
| gray-800 | `#22272D` | Menus, popovers (dark) |
| gray-750 | `#292F36` | Hover (dark) |
| gray-700 | `#323840` | Borders (dark) |
| gray-600 | `#454C55` | Strong borders (dark), secondary text (light) |
| gray-500 | `#5E6570` | Muted text (light) |
| gray-400 | `#8B929C` | Muted text (dark) |
| gray-300 | `#A3AAB3` | Secondary text (dark) |
| gray-200 | `#C9CED4` | Strong borders (light) |
| gray-150 | `#D9DDE2` | Borders (light) |
| gray-100 | `#E9EBEE` | Primary text (dark), hover (light) |
| gray-50  | `#F4F5F7` | Window background (light) |

### Accent and status

| Token | Hex | Use |
|---|---|---|
| blue-500 | `#3566EB` | **Accent fill**: primary buttons, selection, switches. White text on it: 4.9:1 |
| blue-600 | `#2F5AD0` | Accent hover/pressed; accent *text* on light backgrounds (5.5:1) |
| blue-400 | `#6F9BFF` | Accent *text* and focus ring on dark backgrounds (6.6:1) |
| blue-300 | `#8FB0FF` | Accent in high-contrast mode |
| green-400 / green-600 | `#5DBB86` / `#2E7D52` | Success (dark / light) |
| amber-400 / amber-600 | `#D9B048` / `#8F6A12` | Warning (dark / light) |
| red-400 / red-600 | `#E5736F` / `#C23F3B` | Error, destructive (dark / light) |

### Accent colours

Blue is the default. People can choose another accent in Settings; each one
has a fill (white text on it ≥ 4.5:1), a hover shade, and text shades for dark
and light backgrounds. High contrast always uses its own blue.

| Accent | Fill | Text on dark | Text on light |
|---|---|---|---|
| Blue | `#3566EB` | `#6F9BFF` | `#2F5AD0` |
| Teal | `#0E7C79` | `#4CC4BF` | `#0B6C69` |
| Purple | `#6E45E2` | `#A88BFF` | `#5F37CF` |
| Pink | `#C0306F` | `#F287B4` | `#A82A61` |
| Orange | `#B4520C` | `#F3A15C` | `#9C470A` |
| Green | `#2C7A4F` | `#6CC795` | `#246A44` |
| Graphite | `#4B535D` | `#B7BFC9` | `#4B535D` |

The suggested `#3B6EF5` was adjusted to `#3566EB` because white text on
`#3B6EF5` only reaches 4.4:1 (below AA).

### Semantic roles

Apps and themes use roles, never raw palette values:

| Role | Dark | Light | High contrast |
|---|---|---|---|
| `bg` | gray-900 | gray-50 | black |
| `surface` | gray-850 | white | black |
| `elevated` | gray-800 | white | black |
| `border` | gray-700 | gray-150 | white |
| `fg` | gray-100 | gray-900 | white |
| `fg-secondary` | gray-300 | gray-600 | white |
| `fg-muted` | gray-400 | gray-500 | gray-200 |
| `accent` | blue-500 | blue-500 | blue-300 |
| `accent-text` / `focus` | blue-400 | blue-600 / blue-500 | blue-300 |
| `panel` (taskbar) | gray-950 | gray-50 | black |

Dark is the default. Light and High contrast are offered in
**Settings → Appearance**.

## Typography

| Role | Family | Size | Weight |
|---|---|---|---|
| Display (first-run, login) | Inter | 26 px | 600 |
| Title (dialog and page titles) | Inter | 18 px | 600 |
| Heading (section labels) | Inter | 14 px | 600 |
| Body (default UI text) | Inter | 13 px (10 pt) | 400 |
| Caption (secondary info, panel) | Inter | 12 px | 400 |
| Monospace (terminal, editor) | JetBrains Mono | 13 px | 400 |

* Sentence case everywhere ("Keyboard layout", not "Keyboard Layout").
* Never go below 12 px.
* Numbers in the panel use tabular figures.

## Spacing, radii, motion

* 4 px grid: `2 4 8 12 16 24 32`. Inside a control: 8 px. Between controls: 12 px.
  Page margins: 24 px.
* Radii: 4 px (small controls), 6 px (buttons, entries), 8 px (windows, cards),
  12 px (launcher, large dialogs).
* Motion: 120–180 ms, `cubic-bezier(0.2, 0, 0, 1)`, only for hover/press,
  switches and the page transition in the first-run setup. No window or
  workspace animations.

## Logo

* **Monogram**: a geometric "K" in a rounded square (`artwork/logo/kiwi-monogram.svg`).
  Used as the app/OS icon, in the boot splash and in the GRUB menu.
* **Wordmark**: "Kiwi OS" set in Inter SemiBold, converted to outlines, with
  custom spacing (`artwork/logo/kiwi-wordmark*.svg`).
* **Lockup**: monogram left, wordmark right, gap = ½ monogram height.

Usage rules:

* Clear space around the logo: at least the height of the "K" stroke width × 4.
* Use the light version on dark backgrounds and the dark version on light ones.
  The monogram tile is always `blue-500` with a white "K", or white with a
  `gray-900` "K" in monochrome contexts.
* Do not recolour, stretch, outline, add effects, or set the name in another font.
* Minimum size: monogram 16 px, wordmark 64 px wide.

## Iconography

* Icon theme: **Adwaita** (GNOME), for symbolic and file icons.
* Kiwi apps use one set of app icons (`artwork/icons/`): a rounded tile in a
  neutral gray gradient with a single white [Lucide](https://lucide.dev) glyph.
  Only the Kiwi OS icon itself uses the accent colour.
* Panel symbols come from a small subset of Lucide packed as the "Kiwi Icons"
  font.
* Cursor: Adwaita.

## Wallpapers

Six original abstract wallpapers (Slate, Contour, Grid, Arcs, Dune, Prism),
each in dark and light, at 1920×1080 and 3840×2160. They are drawn
procedurally by `scripts/gen-artwork.py` and stored as JPEGs with a fine grain
to avoid banding (about 130 KB at 1080p, 400 KB at 4K). The 4K files are only
used on screens wider than 2560 px. The default is **Slate**. They use only
neutrals and a hint of the accent. Previews are in `artwork/wallpapers/`.

## Sound

Four short sounds, synthesised for Kiwi OS (see `CREDITS.md`): startup, login,
alert and volume change. They play at a low level. Turn them off in
**Settings → Sound** or by clicking the speaker in the panel.

## Writing style

* Short and direct: "Choose a keyboard layout", not "Please select your preferred keyboard layout below."
* Use the reader's words: "Restart", "Shut down", "Log out".
* Buttons are verbs. Titles are nouns.
* French translations follow the same rules (typographic spaces before `: ; ? !`).

## Accessibility

* Text/background pairs meet WCAG AA (4.5:1 for body text); checked automatically by `make theme`.
* A **High contrast** appearance (pure black/white, strong borders).
* Focus is always visible (2 px `focus` ring).
* All actions are reachable with the keyboard.
