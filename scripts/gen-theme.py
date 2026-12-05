#!/usr/bin/env python3
"""Generate every Kiwi OS theme file from design/tokens.json.

    python3 scripts/gen-theme.py          (or: make theme)

Outputs (all committed, never edited by hand):
  overlay/usr/share/themes/Kiwi/gtk-3.0/{gtk.css,gtk-dark.css}       GTK 3, light + dark
  overlay/usr/share/themes/Kiwi-HighContrast/gtk-3.0/gtk.css         GTK 3, high contrast
  overlay/usr/share/themes/Kiwi-{Dark,Light,HighContrast}/openbox-3/themerc   labwc
  overlay/usr/share/kiwi/theme/<variant>/{waybar.css,foot.ini,fuzzel.ini}
  overlay/usr/share/kiwi/theme/tokens.sh                              shell (kiwi-info, prompt)
  package/kiwi-apps/src/lib/kiwi_tokens.py                            Python apps
  board/kiwios/grub/themes/kiwi/theme.txt                             GRUB
  board/kiwios/psplash-colors.mk                                      boot splash
The script fails if a text/background pair does not meet WCAG AA.
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXT = os.path.join(ROOT, "buildroot-external")
OVL = os.path.join(EXT, "overlay")
FULL = os.path.join(ROOT, "debian", "overlay")      # Kiwi OS 2 (Debian edition)
T = json.load(open(os.path.join(ROOT, "design", "tokens.json")))
PAL = T["palette"]
TYPE = T["typography"]
RADIUS = T["radius"]
MOTION = T["motion"]
VARIANTS = ("dark", "light", "highcontrast")
GENERATED = "Generated from design/tokens.json by scripts/gen-theme.py - do not edit."


def color(ref):
    return ref if ref.startswith("#") else PAL[ref]


ACCENTS = T["accents"]
ACCENT = "blue"          # accent used by roles(); main() loops over all accents


def roles(variant):
    r = {k: color(v) for k, v in T["themes"][variant].items()}
    if variant != "highcontrast":
        a = ACCENTS[ACCENT]
        r["accent"], r["accent-hover"] = a["fill"], a["hover"]
        r["accent-text"] = a["text-dark"] if variant == "dark" else a["text-light"]
        r["focus"] = a["text-dark"] if variant == "dark" else a["fill"]
    return r


def accent_dir(style, accent):
    """theme/<dir> for Waybar and fuzzel files."""
    return style if accent == "blue" or style == "highcontrast" else f"{style}-{accent}"


def gtk_name(accent):
    return "Kiwi" if accent == "blue" else "Kiwi-" + ACCENTS[accent]["label"]


def labwc_name(style, accent):
    base = {"dark": "Kiwi-Dark", "light": "Kiwi-Light", "highcontrast": "Kiwi-HighContrast"}[style]
    return base if accent == "blue" or style == "highcontrast" else f"{base}-{ACCENTS[accent]['label']}"


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgba(h, a):
    r, g, b = rgb(h)
    return f"rgba({r}, {g}, {b}, {a})"


def luminance(h):
    out = []
    for c in rgb(h):
        c /= 255
        out.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    print("  wrote", os.path.relpath(path, ROOT))


# --------------------------------------------------------------------- checks
def check_contrast():
    global ACCENT
    failures = []
    for ACCENT in ACCENTS:
        failures += _check_contrast()
    ACCENT = "blue"
    if failures:
        print("WCAG contrast check FAILED:")
        for f in failures:
            print("  ", f)
        sys.exit(1)
    print(f"  contrast check: all pairs meet WCAG AA ({len(ACCENTS)} accent colours)")


def _check_contrast():
    failures = []
    pairs = [
        ("fg", "bg"), ("fg", "view"), ("fg", "chrome"), ("fg", "elevated"),
        ("fg-secondary", "bg"), ("fg-secondary", "view"), ("fg-secondary", "chrome"),
        ("fg-muted", "bg"), ("fg-muted", "view"),
        ("accent-fg", "accent"), ("accent-text", "bg"), ("accent-text", "view"),
        ("panel-fg", "panel"), ("error", "view"), ("success", "view"),
    ]
    for v in VARIANTS:
        r = roles(v)
        need = 7.0 if v == "highcontrast" else 4.5
        for fg, bg in pairs:
            ratio = contrast(r[fg], r[bg])
            req = 4.5 if (v == "highcontrast" and fg in ("accent-fg", "error", "success")) else need
            if ratio < req:
                failures.append(f"{ACCENT}/{v}: {fg} {r[fg]} on {bg} {r[bg]} = {ratio:.2f} (< {req})")
        if contrast("#FFFFFF", r["destructive"]) < 4.5:
            failures.append(f"{v}: white on destructive = {contrast('#FFFFFF', r['destructive']):.2f}")
        # UI component contrast (WCAG 1.4.11): focus ring and borders of inputs
        if contrast(r["focus"], r["view"]) < 3:
            failures.append(f"{ACCENT}/{v}: focus ring contrast {contrast(r['focus'], r['view']):.2f} < 3")
    return failures


# ------------------------------------------------------------------------ GTK
def gtk_css(v):
    r = roles(v)
    base = "gtk-contained-dark.css" if v != "light" else "gtk-contained.css"
    hc = v == "highcontrast"
    border_w = "2px" if hc else "1px"
    rs, rm, rl, rxl = (f"{RADIUS[k]}px" for k in ("sm", "md", "lg", "xl"))
    fast = f"{MOTION['fast-ms']}ms {MOTION['easing']}"
    shadow = "0 0 0 0 transparent" if hc else f"0 2px 10px {rgba('#000000', 0.28 if v == 'dark' else 0.12)}"
    slider_bg = "#FFFFFF" if v != "highcontrast" else "#000000"
    return f"""/* Kiwi GTK 3 theme ({v}). {GENERATED} */
@import url("resource:///org/gtk/libgtk/theme/Adwaita/{base}");

@define-color theme_bg_color {r['bg']};
@define-color theme_fg_color {r['fg']};
@define-color theme_base_color {r['view']};
@define-color theme_text_color {r['fg']};
@define-color theme_selected_bg_color {r['accent']};
@define-color theme_selected_fg_color {r['accent-fg']};
@define-color insensitive_fg_color {r['fg-muted']};
@define-color borders {r['border']};
@define-color warning_color {r['warning']};
@define-color error_color {r['error']};
@define-color success_color {r['success']};
@define-color accent_color {r['accent']};
@define-color accent_text_color {r['accent-text']};

* {{ -gtk-outline-radius: {rm}; }}
*:focus {{ outline: 2px solid {r['focus']}; outline-offset: -2px; }}

window, .background, dialog .dialog-vbox {{ background-color: {r['bg']}; color: {r['fg']}; }}
label {{ text-shadow: none; }}
.dim-label, label.dim-label, .caption {{ color: {r['fg-muted']}; opacity: 1; }}
.title-1 {{ font-size: {TYPE['scale']['display']['px']}px; font-weight: {TYPE['scale']['display']['weight']}; }}
.title-2 {{ font-size: {TYPE['scale']['title']['px']}px; font-weight: {TYPE['scale']['title']['weight']}; }}
.heading {{ font-size: {TYPE['scale']['heading']['px']}px; font-weight: {TYPE['scale']['heading']['weight']}; }}
.caption {{ font-size: {TYPE['scale']['caption']['px']}px; }}
.monospace, textview.monospace {{ font-family: "{TYPE['mono']}", monospace; }}
.accent {{ color: {r['accent-text']}; }}
.success {{ color: {r['success']}; }}
.warning {{ color: {r['warning']}; }}
.error {{ color: {r['error']}; }}
.card {{ background-color: {r['surface']}; border: {border_w} solid {r['border']}; border-radius: {rl}; padding: 12px; }}

/* ---- header bars and window decorations ---- */
headerbar, .titlebar:not(headerbar) {{
  background-image: none; background-color: {r['chrome']}; color: {r['fg']};
  border: none; border-bottom: {border_w} solid {r['border']}; box-shadow: none;
  min-height: 42px; padding: 0 6px; border-radius: {rl} {rl} 0 0;
}}
headerbar:backdrop {{ background-color: {r['chrome']}; color: {r['fg-secondary']}; }}
headerbar .title {{ font-weight: 600; }}
headerbar .subtitle {{ color: {r['fg-muted']}; font-size: 12px; }}
.maximized headerbar, .tiled headerbar {{ border-radius: 0; }}
decoration {{ border-radius: {rl} {rl} 0 0; box-shadow: {shadow}, 0 0 0 1px {r['border']}; }}
decoration:backdrop {{ box-shadow: 0 0 0 1px {r['border']}; }}
headerbar button.titlebutton {{ min-width: 24px; min-height: 24px; padding: 2px; border-radius: 50%; color: {r['fg-secondary']}; }}
headerbar button.titlebutton:hover {{ background-color: {r['hover']}; color: {r['fg']}; }}

/* ---- buttons ---- */
button {{
  background-image: none; background-color: {r['surface-alt']}; color: {r['fg']};
  border: {border_w} solid {r['border']}; border-radius: {rm}; box-shadow: none; text-shadow: none;
  -gtk-icon-shadow: none; min-height: 24px; padding: 4px 12px; transition: background-color {fast};
}}
button:hover {{ background-color: {r['hover']}; }}
button:active, button:checked {{ background-color: {r['border']}; }}
button:disabled {{ background-color: {r['surface']}; color: {r['fg-muted']}; }}
button.flat, headerbar button, button.image-button.flat {{ background-color: transparent; border-color: transparent; }}
button.flat:hover, headerbar button:hover {{ background-color: {r['hover']}; }}
button.flat:checked, headerbar button:checked {{ background-color: {r['border']}; }}
button.suggested-action, button.default {{ background-color: {r['accent']}; border-color: {r['accent']}; color: {r['accent-fg']}; font-weight: 600; }}
button.suggested-action:hover {{ background-color: {r['accent-hover']}; border-color: {r['accent-hover']}; }}
button.suggested-action:disabled {{ background-color: {r['border']}; border-color: {r['border']}; color: {r['fg-muted']}; }}
button.destructive-action {{ background-color: {r['destructive']}; border-color: {r['destructive']}; color: #FFFFFF; font-weight: 600; }}
.linked > button {{ border-radius: 0; }}
.linked > button:first-child {{ border-radius: {rm} 0 0 {rm}; }}
.linked > button:last-child {{ border-radius: 0 {rm} {rm} 0; }}
.linked > button:only-child {{ border-radius: {rm}; }}

/* ---- text entry ---- */
entry, spinbutton:not(.vertical) {{
  background-image: none; background-color: {r['view']}; color: {r['fg']};
  border: {border_w} solid {r['border-strong']}; border-radius: {rm}; box-shadow: none;
  min-height: 30px; padding: 0 8px;
}}
entry:focus, spinbutton:focus {{ border-color: {r['focus']}; box-shadow: inset 0 0 0 1px {r['focus']}; outline: none; }}
entry selection, textview text selection, label selection {{ background-color: {r['accent']}; color: {r['accent-fg']}; }}
entry image {{ color: {r['fg-muted']}; }}

/* ---- views, lists, sidebars ---- */
.view, iconview, treeview.view, textview text, list, listbox {{ background-color: {r['view']}; color: {r['fg']}; }}
.view:selected, iconview:selected, treeview.view:selected, flowbox flowboxchild:selected,
row:selected, list row:selected, *:selected {{ background-color: {r['accent']}; color: {r['accent-fg']}; }}
row:hover:not(:selected) {{ background-color: {r['hover']}; }}
row {{ transition: background-color {fast}; }}
treeview.view header button {{ background-color: {r['chrome']}; border: none; border-bottom: 1px solid {r['border']}; border-radius: 0; color: {r['fg-secondary']}; font-weight: 600; padding: 4px 8px; }}
stacksidebar, stacksidebar list, .sidebar, placessidebar {{ background-color: {r['chrome']}; border-right: 1px solid {r['border']}; }}
stacksidebar row {{ padding: 8px 14px; border-radius: {rm}; margin: 2px 6px; }}
separator {{ background-color: {r['border']}; min-width: 1px; min-height: 1px; }}
frame > border, scrolledwindow.frame {{ border-color: {r['border']}; }}

/* ---- scrollbars (thin, overlay-like) ---- */
scrollbar {{ background-color: transparent; border: none; }}
scrollbar slider {{ background-color: {rgba(r['fg'], 0.6 if hc else 0.28)}; border: 3px solid transparent; border-radius: 10px; min-width: 6px; min-height: 6px; background-clip: padding-box; }}
scrollbar slider:hover {{ background-color: {rgba(r['fg'], 0.45)}; }}

/* ---- switches, checks, radios, scales, progress ---- */
switch {{ background-image: none; background-color: {r['border-strong']}; border: none; border-radius: 14px; color: transparent; }}
switch:checked {{ background-color: {r['accent']}; }}
switch slider {{ background-image: none; background-color: {slider_bg}; border: none; border-radius: 12px; box-shadow: none; margin: 2px; }}
check, radio {{ background-image: none; background-color: {r['view']}; border: {border_w} solid {r['border-strong']}; box-shadow: none; color: {r['accent-fg']}; }}
check:checked, radio:checked, check:indeterminate {{ background-color: {r['accent']}; border-color: {r['accent']}; }}
scale trough, progressbar trough, levelbar trough {{ background-color: {r['border']}; border: none; border-radius: 4px; }}
scale highlight, progressbar progress, levelbar block.filled {{ background-image: none; background-color: {r['accent']}; border: none; border-radius: 4px; }}
scale slider {{ background-image: none; background-color: {slider_bg}; border: {border_w} solid {r['border-strong']}; box-shadow: none; }}

/* ---- menus, popovers, tooltips ---- */
menu, .menu, .context-menu, popover, popover.background {{ background-color: {r['elevated']}; color: {r['fg']}; border: {border_w} solid {r['border']}; border-radius: {rl}; padding: 4px; box-shadow: {shadow}; }}
menuitem, modelbutton {{ padding: 6px 12px; border-radius: {rs}; min-height: 18px; }}
menuitem:hover, modelbutton:hover {{ background-color: {r['accent']}; color: {r['accent-fg']}; }}
tooltip, tooltip.background {{ background-color: {r['elevated']}; color: {r['fg']}; border: 1px solid {r['border']}; border-radius: {rm}; box-shadow: none; }}
tooltip * {{ color: {r['fg']}; }}

/* ---- notebooks, info bars, dialogs ---- */
notebook > header {{ background-color: {r['chrome']}; border-color: {r['border']}; }}
notebook > header tab:checked {{ box-shadow: inset 0 -2px {r['accent']}; color: {r['fg']}; }}
messagedialog .titlebar, messagedialog.background {{ background-color: {r['elevated']}; }}
messagedialog .dialog-action-area button {{ border-radius: 0; border-bottom: none; }}
infobar.info > revealer > box {{ background-color: {r['surface-alt']}; color: {r['fg']}; }}
infobar.error > revealer > box {{ background-color: {r['destructive']}; color: #FFFFFF; }}
searchbar > revealer > box {{ background-color: {r['chrome']}; border-color: {r['border']}; }}
"""


# ---------------------------------------------------------------------- labwc
def labwc_themerc(v):
    r = roles(v)
    bw = 2 if v == "highcontrast" else 1
    return f"""# Kiwi window theme for labwc ({v}). {GENERATED}
border.width: {bw}
padding.height: 9
window.active.border.color: {r['border-strong'] if v != 'highcontrast' else r['focus']}
window.inactive.border.color: {r['border']}
window.active.indicator.toggled-keybind.color: {r['accent']}
window.active.title.bg.color: {r['chrome']}
window.inactive.title.bg.color: {r['chrome']}
window.active.label.text.color: {r['fg']}
window.inactive.label.text.color: {r['fg-muted']}
window.label.text.justify: center
window.button.width: 26
window.button.spacing: 4
window.active.button.unpressed.image.color: {r['fg-secondary']}
window.inactive.button.unpressed.image.color: {r['fg-muted']}
window.button.hover.bg.color: {r['hover']}
window.button.hover.bg.corner-radius: 13
menu.overlap.x: 0
menu.border.width: 1
menu.border.color: {r['border']}
menu.items.bg.color: {r['elevated']}
menu.items.text.color: {r['fg']}
menu.items.active.bg.color: {r['accent']}
menu.items.active.text.color: {r['accent-fg']}
menu.items.padding.x: 12
menu.items.padding.y: 6
menu.separator.width: 1
menu.separator.padding.width: 6
menu.separator.padding.height: 4
menu.separator.color: {r['border']}
menu.title.bg.color: {r['elevated']}
menu.title.text.color: {r['fg-muted']}
osd.bg.color: {r['elevated']}
osd.border.color: {r['border']}
osd.border.width: 1
osd.label.text.color: {r['fg']}
osd.window-switcher.style-classic.width: 50%
osd.window-switcher.style-classic.padding: 6
osd.window-switcher.style-classic.item.padding.x: 10
osd.window-switcher.style-classic.item.padding.y: 6
osd.window-switcher.style-classic.item.active.border.width: 2
osd.window-switcher.style-classic.item.active.border.color: {r['accent']}
osd.window-switcher.style-classic.item.active.bg.color: {r['hover']}
"""


# --------------------------------------------------------------------- waybar
PINNED = ["org.kiwios.Files", "netsurf-gtk3", "foot", "org.kiwios.TextEditor", "org.kiwios.Settings"]
PINNED_FULL = ["org.kiwios.Files", "firefox-esr", "org.kiwios.Store", "foot", "org.kiwios.Settings"]
PIN_KEYS = {"org.kiwios.Files": "files", "netsurf-gtk3": "browser", "firefox-esr": "browser",
            "org.kiwios.Store": "store", "foot": "terminal", "org.kiwios.TextEditor": "editor",
            "org.kiwios.Settings": "settings"}


def waybar_css(v):
    r = roles(v)
    hc = v == "highcontrast"
    rm = RADIUS["md"]
    return f"""/* Kiwi taskbar ({v}). {GENERATED} */
* {{
  font-family: "{TYPE['ui']}", "Kiwi Icons", sans-serif;
  font-size: 13px;
  font-feature-settings: "tnum";
  min-height: 0;
  border: none;
  border-radius: 0;
}}
window#waybar {{
  background: {r['panel']};
  color: {r['panel-fg']};
  border-top: {'2px' if hc else '1px'} solid {r['border']};
}}
tooltip {{ background: {r['elevated']}; border: 1px solid {r['border']}; border-radius: {rm}px; }}
tooltip label {{ color: {r['fg']}; }}

.modules-left {{ margin-left: 6px; }}
.modules-right {{ margin-right: 6px; }}

/* Start button and pinned apps */
#image {{
  padding: 0 9px;
  margin: 5px 1px;
  border-radius: {rm}px;
  transition: background-color {MOTION['fast-ms']}ms;
}}
#image:hover {{ background: {r['hover']}; }}
#image.start {{ padding: 0 11px; margin-right: 6px; }}
#image.pin-settings {{ margin-right: 8px; }}

/* Open windows */
#taskbar button {{
  padding: 0 10px;
  margin: 5px 2px;
  border-radius: {rm}px;
  color: {r['fg-secondary']};
  background: transparent;
  box-shadow: inset 0 -2px transparent;
  transition: background-color {MOTION['fast-ms']}ms;
}}
#taskbar button:hover {{ background: {r['hover']}; }}
#taskbar button.active {{ color: {r['panel-fg']}; background: {r['surface-alt']}; box-shadow: inset 0 -2px {r['accent']}; }}
#taskbar button label {{ font-size: 12px; }}

/* Status area and clock */
#custom-kbd, #custom-network, #custom-volume, #clock {{
  padding: 0 9px;
  margin: 5px 1px;
  border-radius: {rm}px;
  color: {r['panel-fg']};
  transition: background-color {MOTION['fast-ms']}ms;
}}
#custom-kbd:hover, #custom-network:hover, #custom-volume:hover, #clock:hover {{ background: {r['hover']}; }}
#custom-network, #custom-volume {{ font-family: "Kiwi Icons", "{TYPE['ui']}"; font-size: 15px; }}
#custom-kbd {{ font-size: 12px; font-weight: 600; color: {r['fg-secondary']}; }}
#clock {{ font-size: 12px; padding: 0 12px; }}
#custom-network.disconnected, #custom-volume.muted {{ color: {r['fg-muted']}; }}
"""


def waybar_config(pinned=PINNED):
    pins = {}
    for app in pinned:
        key = "image#pin-" + PIN_KEYS[app]
        # image modules read "interval" as an integer: leave it out (= refresh once)
        pins[key] = {"exec": f"kiwi-pin icon {app}", "size": 24,
                     "on-click": f"kiwi-pin run {app}"}
    cfg = {
        "layer": "top", "position": "bottom", "height": T["panel"]["height"], "spacing": 0,
        "modules-left": ["image#start", *pins.keys(), "wlr/taskbar"],
        "modules-center": [],
        "modules-right": ["custom/kbd", "custom/network", "custom/volume", "clock"],
        "image#start": {"exec": "kiwi-pin start", "size": 26, "on-click": "kiwi-menu"},
        **pins,
        "wlr/taskbar": {"format": "{icon} {title:.22}", "icon-size": 20, "icon-theme": "Adwaita",
                        "on-click": "activate", "on-click-middle": "close", "tooltip-format": "{title}"},
        "custom/kbd": {"exec": "kiwi-kbd-indicator", "interval": "once", "signal": 9,
                       "format": "{}", "tooltip": False, "on-click": "kiwi-settings --page keyboard"},
        "custom/network": {"exec": "kiwi-network-status", "return-type": "json", "interval": 5,
                           "format": "{}", "on-click": "kiwi-settings --page network"},
        "custom/volume": {"exec": "kiwi-volume status", "return-type": "json", "interval": 30, "signal": 8,
                          "format": "{}", "on-click": "kiwi-volume mute", "on-scroll-up": "kiwi-volume up",
                          "on-scroll-down": "kiwi-volume down", "on-click-right": "kiwi-settings --page sound"},
        "clock": {"format": "{:L%H:%M\n%e %b %Y}", "justify": "center",
                  "tooltip-format": "<tt>{calendar}</tt>",
                  "calendar": {"mode": "month", "format": {"today": "<b><u>{}</u></b>"}}},
    }
    return f"// Kiwi OS taskbar. {GENERATED}\n" + json.dumps(cfg, indent=2, ensure_ascii=False) + "\n"


# ----------------------------------------------------------------------- foot
def foot_ini(v):
    tv = "light" if v == "light" else "dark"
    t = T["terminal"][tv]
    lines = [f"# Kiwi terminal colours ({v}). {GENERATED}", "[colors]"]
    if v == "highcontrast":
        lines += ["background=000000", "foreground=ffffff"]
    else:
        lines += [f"background={color(t['background'])[1:]}", f"foreground={color(t['foreground'])[1:]}"]
    lines += [f"selection-background={color(t['selection-background'])[1:]}",
              f"selection-foreground={color(t['selection-foreground'])[1:]}"]
    for i, c in enumerate(t["regular"]):
        lines.append(f"regular{i}={color(c)[1:]}")
    for i, c in enumerate(t["bright"]):
        lines.append(f"bright{i}={color(c)[1:]}")
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------- fuzzel
def fuzzel_ini(v):
    r = roles(v)
    h = lambda c, a="ff": c[1:].lower() + a
    return f"""# Kiwi application launcher ({v}). {GENERATED}
[main]
font={TYPE['ui']}:size=11
prompt="  "
icon-theme=Adwaita
icons-enabled=yes
terminal=foot -e
width=36
lines=10
horizontal-pad=16
vertical-pad=12
inner-pad=10
layer=overlay
anchor=bottom
y-margin=52

[colors]
background={h(r['elevated'])}
text={h(r['fg'])}
prompt={h(r['fg-muted'])}
input={h(r['fg'])}
match={h(r['accent-text'])}
selection={h(r['accent'])}
selection-text={h(r['accent-fg'])}
selection-match={h(r['accent-fg'])}
border={h(r['border'])}

[border]
width={2 if v == 'highcontrast' else 1}
radius={RADIUS['xl']}
"""


# ------------------------------------------------------------- shell, python
def tokens_sh():
    out = [f"# Kiwi OS colour tokens for shell scripts. {GENERATED}"]
    for v in VARIANTS:
        for k, c in roles(v).items():
            r, g, b = rgb(c)
            out.append(f"KIWI_{v.upper()}_{k.upper().replace('-', '_')}='{r};{g};{b}'")
    return "\n".join(out) + "\n"


def tokens_py():
    data = {"palette": PAL, "themes": {v: roles(v) for v in VARIANTS}, "accents": ACCENTS,
            "typography": TYPE, "radius": RADIUS, "space": T["space"]}
    return f'"""Kiwi OS design tokens. {GENERATED}"""\n\nTOKENS = {json.dumps(data, indent=4)}\n'


# ------------------------------------------------------------- browser start
START_TEXT = {
    "en": {"title": "New Tab", "private_title": "Private Window", "placeholder": "Search the web",
           "button": "Search", "hint": "Search privately with DuckDuckGo, or type an address above.",
           "private_head": "Private window",
           "private_body": "Pages you visit in this window are not saved. Cookies, history and "
                           "downloads list are deleted when you close it."},
    "fr": {"title": "Nouvel onglet", "private_title": "Fenêtre privée", "placeholder": "Rechercher sur le web",
           "button": "Rechercher",
           "hint": "Recherchez en toute confidentialité avec DuckDuckGo, ou saisissez une adresse ci-dessus.",
           "private_head": "Fenêtre privée",
           "private_body": "Les pages visitées dans cette fenêtre ne sont pas enregistrées. Les cookies "
                           "et l’historique sont supprimés à sa fermeture."},
}


def start_page(v, private, lang):
    r = roles(v)
    t = START_TEXT[lang]
    logo = "kiwi-lockup-light-48.png" if v == "dark" else "kiwi-lockup-dark-48.png"
    banner = ""
    if private:
        banner = f"""  <div class="private"><b>{t['private_head']}</b><br>{t['private_body']}</div>\n"""
    return f"""<!DOCTYPE html>
<!-- {GENERATED} -->
<html lang="{lang}">
<head>
<meta charset="utf-8">
<title>{t['private_title'] if private else t['title']}</title>
<style>
html, body {{ margin: 0; padding: 0; background: {r['bg']}; color: {r['fg']}; font-family: Inter, sans-serif; }}
.page {{ width: 580px; margin: 0 auto; padding-top: 14%; text-align: center; }}
img {{ height: 40px; margin-bottom: 32px; }}
form {{ margin: 0; }}
input.q {{ width: 420px; padding: 10px 14px; font-size: 15px; color: {r['fg']}; background: {r['view']};
          border: 1px solid {r['border-strong']}; border-radius: 6px; }}
input.go {{ padding: 10px 18px; font-size: 15px; color: {r['accent-fg']}; background: {r['accent']};
           border: 1px solid {r['accent']}; border-radius: 6px; font-weight: 600; }}
p {{ color: {r['fg-muted']}; font-size: 13px; margin-top: 18px; }}
.private {{ margin: 0 auto 28px auto; padding: 14px 18px; text-align: left; font-size: 13px; line-height: 1.5;
           background: {r['surface-alt']}; border: 1px solid {r['border']}; border-radius: 8px; color: {r['fg-secondary']}; }}
.private b {{ color: {r['fg']}; font-size: 14px; }}
</style>
</head>
<body>
<div class="page">
  <img src="/usr/share/kiwi/{logo}" alt="Kiwi OS">
{banner}  <form action="https://html.duckduckgo.com/html/" method="get">
    <input class="q" type="text" name="q" placeholder="{t['placeholder']}">
    <input class="go" type="submit" value="{t['button']}">
  </form>
  <p>{t['hint']}</p>
</div>
</body>
</html>
"""


def home_page():
    """Firefox home page (Kiwi OS 2): follows the Light/Dark style and the language."""
    d, l = roles("dark"), roles("light")
    en, fr = START_TEXT["en"], START_TEXT["fr"]
    return f"""<!DOCTYPE html>
<!-- {GENERATED} -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="color-scheme" content="dark light">
<title>{en['title']}</title>
<style>
:root {{ --bg: {l['bg']}; --fg: {l['fg']}; --view: {l['view']}; --border: {l['border-strong']};
        --muted: {l['fg-muted']}; --accent: {l['accent']}; --accent-fg: {l['accent-fg']}; --focus: {l['focus']}; }}
@media (prefers-color-scheme: dark) {{
  :root {{ --bg: {d['bg']}; --fg: {d['fg']}; --view: {d['view']}; --border: {d['border-strong']};
          --muted: {d['fg-muted']}; --accent: {d['accent']}; --accent-fg: {d['accent-fg']}; --focus: {d['focus']}; }}
  .logo-light {{ display: none; }}
  .logo-dark {{ display: inline; }}
}}
html, body {{ margin: 0; padding: 0; background: var(--bg); color: var(--fg); font-family: Inter, sans-serif; }}
.page {{ max-width: 600px; margin: 0 auto; padding: 16vh 24px 0 24px; text-align: center; }}
img {{ height: 44px; margin-bottom: 36px; }}
.logo-dark {{ display: none; }}
form {{ display: flex; gap: 8px; margin: 0; }}
input.q {{ flex: 1; min-width: 0; padding: 11px 14px; font: inherit; font-size: 15px; color: var(--fg);
          background: var(--view); border: 1px solid var(--border); border-radius: 6px; }}
input.q:focus {{ outline: 2px solid var(--focus); outline-offset: 1px; }}
button {{ padding: 11px 18px; font: inherit; font-size: 15px; font-weight: 600; color: var(--accent-fg);
         background: var(--accent); border: 1px solid var(--accent); border-radius: 6px; cursor: pointer; }}
p {{ color: var(--muted); font-size: 13px; margin-top: 18px; }}
</style>
</head>
<body>
<div class="page">
  <img class="logo-light" src="/usr/share/kiwi/kiwi-lockup-dark-48.png" alt="Kiwi OS">
  <img class="logo-dark" src="/usr/share/kiwi/kiwi-lockup-light-48.png" alt="Kiwi OS">
  <form action="https://duckduckgo.com/" method="get">
    <input class="q" id="q" type="search" name="q" placeholder="{en['placeholder']}" autofocus>
    <button id="go" type="submit">{en['button']}</button>
  </form>
  <p id="hint">{en['hint']}</p>
</div>
<script>
if ((navigator.language || "").toLowerCase().startsWith("fr")) {{
  document.documentElement.lang = "fr";
  document.title = {json.dumps(fr['title'])};
  document.getElementById("q").placeholder = {json.dumps(fr['placeholder'])};
  document.getElementById("go").textContent = {json.dumps(fr['button'])};
  document.getElementById("hint").textContent = {json.dumps(fr['hint'])};
}}
</script>
</body>
</html>
"""


# ----------------------------------------------------------- GRUB and splash
def grub_theme():
    import re
    r = roles("dark")
    svg = open(os.path.join(ROOT, "artwork/logo/kiwi-lockup-light.svg")).read()
    ratio = float(re.search(r'width="([0-9.]+)" height="100"', svg).group(1)) / 100
    logo_h = 44                       # matches gen-artwork.py (logo.png height)
    logo_w = round(ratio * logo_h)
    return f"""# Kiwi OS GRUB theme. {GENERATED}
title-text: ""
desktop-color: "{PAL['gray-950']}"
terminal-font: "Inter Regular 18"
terminal-left: "10%"
terminal-top: "10%"
terminal-width: "80%"
terminal-height: "80%"
terminal-box: "terminal_*.png"

+ image {{
	left = 50%-260+18
	top = 44%-{logo_h + 48}
	file = "logo.png"
}}

+ boot_menu {{
	left = 50%-260
	top = 44%
	width = 520
	height = 44%
	item_font = "Inter Regular 18"
	selected_item_font = "Inter Regular 18"
	item_color = "{r['fg-secondary']}"
	selected_item_color = "{r['fg']}"
	item_height = 42
	item_padding = 18
	item_spacing = 4
	icon_width = 0
	icon_height = 0
	item_icon_space = 0
	selected_item_pixmap_style = "select_*.png"
	scrollbar = false
}}

+ progress_bar {{
	id = "__timeout__"
	left = 50%-260
	top = 90%
	width = 520
	height = 2
	show_text = false
	fg_color = "{r['accent']}"
	bg_color = "{r['border']}"
	border_color = "{r['border']}"
}}

+ label {{
	top = 93%
	left = 0
	width = 100%
	align = "center"
	color = "{r['fg-muted']}"
	font = "Inter Regular 13"
	text = "Use the arrow keys and Enter to choose. Press E to edit or C for a command line."
}}
"""


def psplash_mk():
    r = roles("dark")
    c = lambda h: ",".join(f"0x{x:02x}" for x in rgb(h))
    return f"""# Boot splash colours. {GENERATED}
KIWIOS_PSPLASH_BG = {c(PAL['gray-950'])}
KIWIOS_PSPLASH_TEXT = {c(r['fg-muted'])}
KIWIOS_PSPLASH_BAR = {c(r['accent'])}
KIWIOS_PSPLASH_BAR_BG = {c(PAL['gray-800'])}
"""


# ================================================================ Kiwi OS 2 glass
# Kiwi OS 2 (debian/overlay) uses a lighter, glassier look: a translucent top
# bar, the Kiwi Dock, rounded windows with traffic-light buttons and shadows.
# The files below replace the shared (Lite) ones in the Kiwi OS 2 image.
TRAFFIC = {"close": "#FF5F57", "iconify": "#FEBC2E", "max": "#28C840"}
TRAFFIC_RIM = {"close": "#E0443E", "iconify": "#DEA123", "max": "#1AAB29"}


def glass_roles(v):
    """Window colours for Kiwi OS 2: a touch lighter chrome, like frosted glass."""
    r = roles(v)
    if v == "dark":
        r.update({"chrome": "#24272E", "bg": "#1C1E23", "view": "#1C1E23", "surface": "#24272E",
                  "surface-alt": "#2C3038", "hover": "#30343C", "elevated": "#2A2D35",
                  "sidebar": "#22252C", "border": "#363A43"})
    elif v == "light":
        r.update({"chrome": "#F2F3F6", "bg": "#FFFFFF", "view": "#FFFFFF", "surface": "#FFFFFF",
                  "surface-alt": "#ECEEF2", "hover": "#E6E8EE", "elevated": "#FFFFFF",
                  "sidebar": "#F2F3F6", "border": "#DADDE3"})
    else:
        r["sidebar"] = r["chrome"]
    return r


def traffic_svg(kind, state, hover):
    """Title bar button: a coloured dot (grey when the window is inactive);
    the symbol appears when the pointer is over it."""
    if state == "inactive" and not hover:
        fill, rim = "#8E929B", "#7A7E87"
        fill_op = "0.55"
    else:
        fill, rim, fill_op = TRAFFIC[kind], TRAFFIC_RIM[kind], "1"
    sym = ""
    if hover:
        ink = 'stroke="#4D0000" stroke-opacity="0.7" stroke-width="1.3" stroke-linecap="round" fill="none"'
        if kind == "close":
            sym = f'<path d="M7.6 7.6 L12.4 12.4 M12.4 7.6 L7.6 12.4" {ink}/>'
        elif kind == "iconify":
            sym = f'<path d="M7 10 H13" {ink.replace("#4D0000", "#5A3A00")}/>'
        else:
            sym = '<path d="M7.4 12.6 L7.4 8.6 L11.4 12.6 Z M12.6 7.4 L12.6 11.4 L8.6 7.4 Z" fill="#004D00" fill-opacity="0.7"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20">'
            f'<circle cx="10" cy="10" r="6" fill="{fill}" fill-opacity="{fill_op}" stroke="{rim}" '
            f'stroke-opacity="0.6" stroke-width="0.6"/>{sym}</svg>\n')


def labwc_themerc_glass(v):
    r = glass_roles(v)
    hc = v == "highcontrast"
    shadow_a = "#00000070" if v == "dark" else "#0000003A"
    shadow_i = "#00000045" if v == "dark" else "#00000022"
    return f"""# Kiwi OS 2 window theme for labwc ({v}). {GENERATED}
border.width: {2 if hc else 1}
window.titlebar.padding.width: 10
window.titlebar.padding.height: 6
window.active.border.color: {r['focus'] if hc else ('#3E434D' if v == 'dark' else '#CDD1D8')}
window.inactive.border.color: {r['border'] if hc else ('#30343B' if v == 'dark' else '#D9DCE2')}
window.active.indicator.toggled-keybind.color: {r['accent']}
window.active.title.bg.color: {r['chrome']}
window.inactive.title.bg.color: {r['chrome'] if hc else ('#202329' if v == 'dark' else '#F6F7F9')}
window.active.label.text.color: {r['fg']}
window.inactive.label.text.color: {r['fg-muted']}
window.label.text.justify: center
window.button.width: 20
window.button.height: 20
window.button.spacing: 2
window.button.hover.bg.corner-radius: 10
window.active.button.unpressed.image.color: {r['fg-secondary']}
window.inactive.button.unpressed.image.color: {r['fg-muted']}
window.active.shadow.size: {0 if hc else 28}
window.inactive.shadow.size: {0 if hc else 16}
window.active.shadow.color: {shadow_a}
window.inactive.shadow.color: {shadow_i}
menu.overlap.x: 0
menu.border.width: 1
menu.border.color: {r['border']}
menu.items.bg.color: {r['elevated']}
menu.items.text.color: {r['fg']}
menu.items.active.bg.color: {r['accent']}
menu.items.active.text.color: {r['accent-fg']}
menu.items.padding.x: 14
menu.items.padding.y: 7
menu.separator.width: 1
menu.separator.padding.width: 8
menu.separator.padding.height: 4
menu.separator.color: {r['border']}
menu.title.bg.color: {r['elevated']}
menu.title.text.color: {r['fg-muted']}
osd.bg.color: {r['elevated']}
osd.border.color: {r['border']}
osd.border.width: 1
osd.label.text.color: {r['fg']}
osd.window-switcher.width: 50%
osd.window-switcher.padding: 8
osd.window-switcher.item.padding.x: 12
osd.window-switcher.item.padding.y: 8
osd.window-switcher.item.active.border.width: 2
"""


EASE = "cubic-bezier(0.2, 0, 0, 1)"   # ease-out used by every Kiwi transition


def gtk_css_glass(v):
    """GTK 3 theme for Kiwi OS 2: the shared theme plus rounder, softer surfaces
    and traffic-light title bar buttons."""
    r = glass_roles(v)
    hc = v == "highcontrast"
    base = gtk_css(v)
    # the shared theme uses roles(); swap in the glass chrome colours
    for k in ("chrome", "bg", "view", "surface", "surface-alt", "hover", "elevated", "border"):
        base = base.replace(roles(v)[k] + ";", r[k] + ";").replace(roles(v)[k] + " ", r[k] + " ")
    dark = v != "light"
    shadow = "0 0 0 0 transparent" if hc else ("0 14px 36px rgba(0, 0, 0, 0.45), 0 2px 6px rgba(0, 0, 0, 0.25)" if dark
                                else "0 14px 36px rgba(20, 30, 50, 0.18), 0 2px 6px rgba(20, 30, 50, 0.10)")
    pop_shadow = "none" if hc else ("0 10px 28px rgba(0, 0, 0, 0.40)" if dark else "0 10px 28px rgba(20, 30, 50, 0.16)")
    idle = "#4A4E57" if dark else "#D2D5DB"
    glass = f"""
/* ================= Kiwi OS 2 glass ================= */
decoration {{ border-radius: 12px; box-shadow: {shadow}, 0 0 0 1px {rgba('#FFFFFF', 0.10) if dark else rgba('#000000', 0.10)}; }}
decoration:backdrop {{ box-shadow: {'0 0 0 0 transparent' if hc else ('0 8px 22px rgba(0, 0, 0, 0.30)' if dark else '0 8px 22px rgba(20, 30, 50, 0.10)')}, 0 0 0 1px {rgba('#FFFFFF', 0.07) if dark else rgba('#000000', 0.08)}; }}
.maximized decoration, .tiled decoration, .fullscreen decoration {{ border-radius: 0; }}
headerbar, .titlebar:not(headerbar) {{ border-radius: 12px 12px 0 0; min-height: 46px; background-color: {r['chrome']};
  box-shadow: inset 0 1px {rgba('#FFFFFF', 0.06) if dark else rgba('#FFFFFF', 0.9)}; }}
headerbar:backdrop {{ background-color: {r['chrome']}; }}
headerbar .title {{ font-weight: 600; font-size: 13px; }}
messagedialog .titlebar, messagedialog headerbar {{ min-height: 0; padding: 0; border: none;
  background-color: transparent; box-shadow: none; }}

/* traffic-light window buttons */
headerbar button.titlebutton, .titlebar button.titlebutton {{
  min-width: 14px; min-height: 14px; padding: 0; margin: 0 2px; border: none; border-radius: 50%;
  background-image: none; box-shadow: inset 0 0 0 1px rgba(0, 0, 0, 0.12); color: transparent;
  -gtk-icon-shadow: none; transition: background-color 150ms ease, color 150ms ease;
}}
headerbar button.titlebutton image {{ -gtk-icon-transform: scale(0.72); margin: -1px; }}
headerbar button.titlebutton.close {{ background-color: {TRAFFIC['close']}; }}
headerbar button.titlebutton.minimize {{ background-color: {TRAFFIC['iconify']}; }}
headerbar button.titlebutton.maximize {{ background-color: {TRAFFIC['max']}; }}
headerbar button.titlebutton:hover, headerbar button.titlebutton:hover:backdrop {{ color: rgba(0, 0, 0, 0.62); }}
headerbar button.titlebutton:hover:backdrop.close {{ background-color: {TRAFFIC['close']}; }}
headerbar button.titlebutton:hover:backdrop.minimize {{ background-color: {TRAFFIC['iconify']}; }}
headerbar button.titlebutton:hover:backdrop.maximize {{ background-color: {TRAFFIC['max']}; }}
headerbar button.titlebutton:active {{ box-shadow: inset 0 0 0 20px rgba(0, 0, 0, 0.18); }}
headerbar:backdrop button.titlebutton {{ background-color: {idle}; }}

/* rounder controls */
button, entry, spinbutton:not(.vertical), combobox button {{ border-radius: 8px; }}
button {{ box-shadow: {'none' if hc else ('0 1px 1px rgba(0, 0, 0, 0.25)' if dark else '0 1px 1px rgba(0, 0, 0, 0.08)')}; transition: background-color 150ms ease, box-shadow 150ms ease; }}
button.flat, headerbar button:not(.titlebutton), button.image-button.flat {{ box-shadow: none; }}
button:active {{ box-shadow: none; }}
button.suggested-action {{ box-shadow: 0 1px 2px {rgba(r['accent'], 0.45)}; }}
entry:focus, spinbutton:focus {{ box-shadow: 0 0 0 3px {rgba(r['accent'], 0.35)}; border-color: {r['accent']}; }}
.card {{ border-radius: 12px; }}

/* sidebars */
stacksidebar, stacksidebar list, .sidebar, placessidebar, placessidebar list {{ background-color: {r['sidebar']}; }}
stacksidebar row, placessidebar row {{ border-radius: 8px; margin: 1px 8px; padding: 7px 12px; }}
stacksidebar row:selected, placessidebar row:selected {{ background-color: {rgba(r['accent'], 0.92)}; color: {r['accent-fg']}; }}

/* menus, popovers, tooltips: floating glass */
menu, .menu, .context-menu {{ border-radius: 10px; padding: 5px; box-shadow: {pop_shadow};
  background-color: {rgba(r['elevated'], 0.97)}; }}
popover, popover.background {{ border-radius: 12px; padding: 6px; box-shadow: {pop_shadow};
  background-color: {rgba(r['elevated'], 0.98)}; }}
menuitem, modelbutton {{ border-radius: 6px; padding: 5px 10px; }}
tooltip, tooltip.background {{ border-radius: 8px; background-color: {rgba(r['elevated'], 0.96)}; }}

/* switches like a phone */
switch {{ min-width: 38px; min-height: 22px; border-radius: 12px; transition: background-color 180ms ease; }}
switch slider {{ min-width: 18px; min-height: 18px; border-radius: 50%; box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3); }}
scale slider {{ min-width: 18px; min-height: 18px; border-radius: 50%; box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3); border: none; }}
scale trough, progressbar trough {{ border-radius: 6px; min-height: 5px; }}
check {{ border-radius: 5px; }}

/* thin overlay scrollbars: a hairline until the pointer comes near */
scrollbar slider {{ min-width: 7px; min-height: 7px; border-radius: 8px; }}
scrollbar.overlay-indicator:not(.dragging):not(.hovering) slider {{ min-width: 4px; min-height: 4px; }}

/* motion: one timing for every control (GTK turns transitions off with Reduce motion) */
button, modelbutton, menuitem, row, entry, spinbutton, check, radio, notebook tab, link,
combobox button, stacksidebar row, placessidebar row, scale slider, expander {{
  transition: background-color 140ms {EASE}, color 140ms {EASE}, border-color 140ms {EASE},
              box-shadow 160ms {EASE}, opacity 140ms {EASE}; }}
scrollbar slider {{ transition: background-color 150ms {EASE}, min-width 150ms {EASE}, min-height 150ms {EASE}; }}
switch {{ transition: background-color 180ms {EASE}, border-color 180ms {EASE}; }}
switch slider {{ transition: box-shadow 160ms {EASE}; }}
switch:active slider {{ box-shadow: 0 1px 4px rgba(0, 0, 0, 0.35); }}
scale slider:hover {{ box-shadow: 0 1px 4px rgba(0, 0, 0, 0.35), 0 0 0 4px {rgba(r['accent'], 0.18)}; }}
scale slider:active {{ box-shadow: 0 1px 4px rgba(0, 0, 0, 0.35), 0 0 0 6px {rgba(r['accent'], 0.25)}; }}
check:checked, radio:checked {{ box-shadow: 0 1px 2px {rgba(r['accent'], 0.40)}; }}
button:focus:not(:hover):not(.titlebutton):not(.flat), check:focus, radio:focus, switch:focus {{
  box-shadow: 0 0 0 3px {rgba(r['accent'], 0.30)}; }}
entry {{ border-radius: 8px; }}
entry:focus {{ transition: border-color 120ms {EASE}, box-shadow 120ms {EASE}; }}
progressbar progress {{ border-radius: 6px; }}
spinner {{ color: {r['accent']}; }}
"""
    if hc:
        glass = glass.replace("rgba(0, 0, 0, 0.62)", "#000000")
    return base + glass


def waybar_css_glass(v):
    """Top bar: one line of translucent glass across the top of the screen."""
    r = glass_roles(v)
    hc = v == "highcontrast"
    dark = v != "light"
    bg = "#000000" if hc else (rgba("#111318", 0.55) if dark else rgba("#FFFFFF", 0.52))
    fg = "#FFFFFF" if dark else "#14161A"
    hover = rgba("#FFFFFF", 0.14) if dark else rgba("#000000", 0.08)
    line = rgba("#FFFFFF", 0.07) if dark else rgba("#FFFFFF", 0.6)
    return f"""/* Kiwi OS 2 top bar ({v}). {GENERATED} */
* {{
  font-family: "{TYPE['ui']}", "Kiwi Icons", sans-serif;
  font-size: 13px;
  font-feature-settings: "tnum";
  min-height: 0;
  border: none;
  border-radius: 0;
}}
window#waybar {{
  background: {bg};
  color: {fg};
  border-bottom: {'2px solid #FFFFFF' if hc else '1px solid ' + line};
}}
tooltip {{ background: {rgba(r['elevated'], 0.97)}; border: 1px solid {r['border']}; border-radius: 8px; }}
tooltip label {{ color: {r['fg']}; }}

.modules-left {{ margin-left: 8px; }}
.modules-right {{ margin-right: 8px; }}

#image.kiwi, #custom-app, #custom-kbd, #network, #custom-volume, #custom-control, #clock {{
  padding: 0 9px;
  margin: 3px 1px;
  border-radius: 7px;
  color: {fg};
  transition: background-color 150ms ease;
}}
#image.kiwi {{ padding: 0 10px; }}
#image.kiwi:hover, #custom-kbd:hover, #network:hover, #custom-volume:hover,
#custom-control:hover, #clock:hover {{ background: {hover}; }}
#custom-app {{ font-weight: 700; padding-left: 6px; }}
#network, #custom-volume, #custom-control {{ font-family: "Kiwi Icons", "{TYPE['ui']}"; font-size: 15px; }}
#custom-kbd {{ font-size: 11px; font-weight: 700; }}
#clock {{ font-weight: 500; padding: 0 10px; }}
#network.disconnected, #custom-volume.muted {{ opacity: 0.6; }}
/* plugin buttons (kiwi-plugins) */
.kiwi-plugin {{
  padding: 0 8px;
  margin: 3px 1px;
  border-radius: 7px;
  color: {fg};
  font-family: "Kiwi Icons", "{TYPE['ui']}";
  font-size: 15px;
  transition: background-color 150ms ease;
}}
.kiwi-plugin:hover {{ background: {hover}; }}
.kiwi-plugin.active {{ background: {rgba("#FF453A", 0.85)}; color: #FFFFFF; font-family: "{TYPE['ui']}", "Kiwi Icons"; font-size: 12px; font-weight: 600; }}
.kiwi-plugin.busy {{ opacity: 0.6; }}
"""


def waybar_config_glass():
    icon = {}
    with open(os.path.join(ROOT, "buildroot-external/overlay/usr/share/kiwi/theme/icons.sh"), encoding="utf-8") as f:
        for line in f:
            if line.startswith("KIWI_ICON_"):
                k, _, v = line.strip().partition("=")
                icon[k[len("KIWI_ICON_"):]] = v.strip("'")
    cfg = {
        "layer": "top", "position": "top", "height": 30, "spacing": 0,
        "modules-left": ["image#kiwi", "custom/app"],
        "modules-center": [],
        "modules-right": ["group/kiwi-plugins", "custom/kbd", "network", "custom/volume", "custom/control",
                          "clock"],
        # plugin buttons: "group/kiwi-plugins" is written at each login by "kiwi-plugins bar"
        "include": ["$XDG_RUNTIME_DIR/kiwi-plugins-bar.json"],
        "image#kiwi": {"exec": "kiwi-pin logo", "size": 16, "on-click": "kiwi-control system",
                       "tooltip": False},
        "custom/app": {"exec": "kiwi-pin active", "interval": "once", "signal": 10, "format": "{}",
                       "tooltip": False, "on-click": "kiwi-control system"},
        "custom/kbd": {"exec": "kiwi-kbd-indicator", "interval": "once", "signal": 9,
                       "format": "{}", "tooltip": False, "on-click": "kiwi-settings --page keyboard"},
        # built-in module: follows the kernel's network events, no script every few seconds
        "network": {"interval": 60, "format-ethernet": icon["ETHERNET_PORT"], "format-wifi": icon["WIFI"],
                    "format-linked": icon["ETHERNET_PORT"], "format-disconnected": icon["UNPLUG"],
                    "format-disabled": icon["UNPLUG"], "tooltip-format-ethernet": "{ifname}  {ipaddr}",
                    "tooltip-format-wifi": "{essid}  {ipaddr}", "tooltip-format-disconnected": "",
                    "on-click": "kiwi-control"},
        "custom/volume": {"exec": "kiwi-volume status", "return-type": "json", "interval": 60, "signal": 8,
                          "format": "{}", "on-click": "kiwi-control", "on-scroll-up": "kiwi-volume up",
                          "on-scroll-down": "kiwi-volume down"},
        "custom/control": {"exec": "kiwi-pin control-icon", "interval": "once", "format": "{}",
                           "tooltip": False, "on-click": "kiwi-control"},
        "clock": {"format": "{:L%a %e %b  %H:%M}", "tooltip-format": "<tt>{calendar}</tt>",
                  "calendar": {"mode": "month", "format": {"today": "<b><u>{}</u></b>"}}},
    }
    return f"// Kiwi OS 2 top bar. {GENERATED}\n" + json.dumps(cfg, indent=2, ensure_ascii=False) + "\n"


def mako_config(v):
    r = glass_roles(v)
    hc = v == "highcontrast"
    return f"""# Kiwi OS 2 notifications ({v}). {GENERATED}
font={TYPE['ui']} 10
width=360
height=160
margin=10
padding=14
border-size={2 if hc else 1}
border-radius=14
icons=1
max-icon-size=40
default-timeout=6000
anchor=top-right
outer-margin=36,0,0,0
background-color={r['elevated']}F2
text-color={r['fg']}
border-color={r['border'] if not hc else '#FFFFFF'}
progress-color=over {r['accent']}
max-history=30
# a soft chime (kiwi-sound skips it when system sounds are off or muted)
on-notify=exec kiwi-sound play notify

[urgency=critical]
default-timeout=0
border-color={r['error']}

[mode=do-not-disturb]
invisible=1
on-notify=none
"""


def write_glass():
    """Kiwi OS 2 files, written under debian/overlay."""
    global ACCENT
    th = os.path.join(FULL, "usr/share/themes")
    for ACCENT in ACCENTS:
        g = gtk_name(ACCENT)
        write(os.path.join(th, g, "gtk-3.0/gtk.css"), gtk_css_glass("light"))
        write(os.path.join(th, g, "gtk-3.0/gtk-dark.css"), gtk_css_glass("dark"))
        for v in ("dark", "light"):
            write(os.path.join(th, labwc_name(v, ACCENT), "openbox-3/themerc"), labwc_themerc_glass(v))
            d = os.path.join(FULL, "usr/share/kiwi/theme", accent_dir(v, ACCENT))
            write(os.path.join(d, "waybar.css"), waybar_css_glass(v))
    ACCENT = "blue"
    write(os.path.join(th, "Kiwi-HighContrast/gtk-3.0/gtk.css"), gtk_css_glass("highcontrast"))
    write(os.path.join(th, "Kiwi-HighContrast/gtk-3.0/gtk-dark.css"), gtk_css_glass("highcontrast"))
    write(os.path.join(th, "Kiwi-HighContrast/openbox-3/themerc"), labwc_themerc_glass("highcontrast"))
    write(os.path.join(FULL, "usr/share/kiwi/theme/highcontrast/waybar.css"), waybar_css_glass("highcontrast"))
    for v in VARIANTS:
        write(os.path.join(FULL, "usr/share/kiwi/theme", v, "mako"), mako_config(v))
    # traffic-light buttons, shared by every Kiwi labwc theme through a link
    btn = os.path.join(FULL, "usr/share/kiwi/theme/buttons")
    names = {"close": ["close"], "iconify": ["iconify"], "max": ["max", "max_toggled"]}
    for kind, files in names.items():
        for f in files:
            for state in ("active", "inactive"):
                write(os.path.join(btn, f"{f}-{state}.svg"), traffic_svg(kind, state, False))
                write(os.path.join(btn, f"{f}_hover-{state}.svg"), traffic_svg(kind, state, True))
    write(os.path.join(FULL, "etc/xdg/waybar/config.jsonc"), waybar_config_glass())


def main():
    global ACCENT
    print("Kiwi OS theme generator")
    check_contrast()
    th = os.path.join(OVL, "usr/share/themes")
    for ACCENT in ACCENTS:
        g = gtk_name(ACCENT)
        write(os.path.join(th, g, "gtk-3.0/gtk.css"), gtk_css("light"))
        write(os.path.join(th, g, "gtk-3.0/gtk-dark.css"), gtk_css("dark"))
        for v in ("dark", "light"):
            write(os.path.join(th, labwc_name(v, ACCENT), "openbox-3/themerc"), labwc_themerc(v))
            d = os.path.join(OVL, "usr/share/kiwi/theme", accent_dir(v, ACCENT))
            write(os.path.join(d, "waybar.css"), waybar_css(v))
            write(os.path.join(d, "fuzzel.ini"), fuzzel_ini(v))
    ACCENT = "blue"
    write(os.path.join(th, "Kiwi-HighContrast/gtk-3.0/gtk.css"), gtk_css("highcontrast"))
    write(os.path.join(th, "Kiwi-HighContrast/gtk-3.0/gtk-dark.css"), gtk_css("highcontrast"))
    write(os.path.join(th, "Kiwi-HighContrast/openbox-3/themerc"), labwc_themerc("highcontrast"))
    hc = os.path.join(OVL, "usr/share/kiwi/theme/highcontrast")
    write(os.path.join(hc, "waybar.css"), waybar_css("highcontrast"))
    write(os.path.join(hc, "fuzzel.ini"), fuzzel_ini("highcontrast"))
    for v in VARIANTS:
        write(os.path.join(OVL, "usr/share/kiwi/theme", v, "foot.ini"), foot_ini(v))
    write(os.path.join(OVL, "usr/share/kiwi/theme/tokens.sh"), tokens_sh())
    write(os.path.join(OVL, "etc/xdg/waybar/config.jsonc"), waybar_config())
    for v in ("dark", "light"):
        for lang in ("en", "fr"):
            sfx = "" if lang == "en" else "-fr"
            write(os.path.join(OVL, f"usr/share/kiwi/start/{v}{sfx}.html"), start_page(v, False, lang))
            write(os.path.join(OVL, f"usr/share/kiwi/start/private-{v}{sfx}.html"), start_page(v, True, lang))
    write(os.path.join(FULL, "usr/share/kiwi/start/home.html"), home_page())
    write(os.path.join(EXT, "package/kiwi-apps/src/lib/kiwi_tokens.py"), tokens_py())
    write(os.path.join(EXT, "board/kiwios/grub/themes/kiwi/theme.txt"), grub_theme())
    write(os.path.join(EXT, "board/kiwios/psplash-colors.mk"), psplash_mk())
    write_glass()


if __name__ == "__main__":
    main()
