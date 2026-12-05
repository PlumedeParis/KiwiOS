# SPDX-License-Identifier: MIT
"""Shared helpers for the Kiwi OS apps (GTK 3).

Colours and type come from the Kiwi GTK theme and from kiwi_tokens (generated
from design/tokens.json). Apps use the theme's style classes: title-1, title-2,
heading, caption, dim-label, card, monospace, suggested-action, destructive-action.
"""

import os
import subprocess

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk  # noqa: E402,F401

from kiwi_tokens import TOKENS  # noqa: E402

CONFIG_DIR = os.path.join(GLib.get_user_config_dir(), "kiwi")
NBSP = " "   # narrow no-break space, used before ':' ';' '?' '!' in French

# --------------------------------------------------------------------------
# Translations: English source strings, French translations.
# --------------------------------------------------------------------------
_FR = {
    # common
    "Open": "Ouvrir", "Save": "Enregistrer", "Save As…": "Enregistrer sous…", "Full Screen": "Plein écran",
    "Search settings": "Rechercher un réglage", "No settings found": "Aucun réglage trouvé",
    "Cancel": "Annuler", "Close": "Fermer", "Apply": "Appliquer", "Back": "Retour",
    "Next": "Suivant", "Done": "Terminé", "Skip": "Passer", "Retry": "Réessayer",
    "Delete": "Supprimer", "Rename": "Renommer", "New Folder": "Nouveau dossier",
    "Copy": "Copier", "Cut": "Couper", "Paste": "Coller", "Properties": "Propriétés",
    "Forward": "Suivant", "Up": "Dossier parent", "Home": "Dossier personnel",
    "Refresh": "Actualiser", "Show Hidden Files": "Afficher les fichiers cachés",
    "Open Terminal Here": "Ouvrir un terminal ici", "Name": "Nom", "Size": "Taille",
    "Error": "Erreur", "Find": "Rechercher", "Open With Text Editor": "Ouvrir avec l’éditeur de texte",
    # app names
    "Files": "Fichiers", "Text Editor": "Éditeur de texte", "Image Viewer": "Visionneuse d’images",
    "Calculator": "Calculatrice", "System Monitor": "Moniteur système", "Settings": "Paramètres",
    "Terminal": "Terminal", "Web Browser": "Navigateur web",
    # files
    "Folder name": "Nom du dossier", "New name": "Nouveau nom",
    "Delete permanently?": f"Supprimer définitivement{NBSP}?",
    "This cannot be undone.": "Cette action est irréversible.",
    "items": "éléments", "item": "élément", "Documents": "Documents", "Downloads": "Téléchargements",
    "Pictures": "Images", "Computer": "Ordinateur", "Temporary Files": "Fichiers temporaires",
    "This folder is empty": "Ce dossier est vide",
    "Trash": "Corbeille", "Move to Trash": "Mettre à la corbeille", "Empty Trash": "Vider la corbeille",
    "Restore": "Restaurer", "Delete Permanently": "Supprimer définitivement",
    "Empty the Trash?": f"Vider la corbeille{NBSP}?",
    "All items in the Trash will be deleted permanently.":
        "Tous les éléments de la corbeille seront supprimés définitivement.",
    "The Trash is empty": "La corbeille est vide",
    "Desktop & Dock": "Bureau et Dock", "Dock size": "Taille du Dock", "Small": "Petite", "Medium": "Moyenne",
    "Large": "Grande", "Position on screen": "Position à l’écran", "Left": "Gauche", "Bottom": "Bas",
    "Right": "Droite", "Effects": "Effets", "Magnification": "Agrandissement",
    "Icons grow when the pointer is over them.": "Les icônes grandissent sous le pointeur.",
    "Reduce motion": "Réduire les animations",
    "Fewer animations: menus and panels appear at once.":
        f"Moins d’animations{NBSP}: les menus et panneaux apparaissent directement.",
    "Tip: right-click an app in the Dock or in Launchpad to keep it in the Dock.":
        f"Astuce{NBSP}: faites un clic droit sur une application dans le Dock ou le Launchpad pour la garder dans le Dock.",
    "Notifications": "Notifications", "Do Not Disturb": "Ne pas déranger",
    "Notifications are not shown while this is on.": "Les notifications ne s’affichent pas tant que c’est activé.",
    "Also in Control Center (top right of the screen).": "Aussi dans le Centre de contrôle (en haut à droite de l’écran).",
    # editor
    "Untitled": "Sans titre", "New": "Nouveau",
    "Save changes before closing?": f"Enregistrer les modifications avant de fermer{NBSP}?",
    "Your changes will be lost if you don’t save them.": "Vos modifications seront perdues si vous ne les enregistrez pas.",
    "Close Without Saving": "Fermer sans enregistrer",
    "Line": "Ligne", "Column": "Colonne", "Wrap Lines": "Retour à la ligne",
    # viewer
    "Zoom In": "Zoom avant", "Zoom Out": "Zoom arrière", "Best Fit": "Ajuster à la fenêtre",
    "Rotate": "Pivoter", "Previous": "Précédente", "Next Image": "Suivante",
    "No image open": "Aucune image ouverte", "Images": "Images",
    "Open an image to view it.": "Ouvrez une image pour l’afficher.",
    # monitor
    "Processor": "Processeur", "Memory": "Mémoire", "Processes": "Processus", "End Process": "Terminer le processus",
    "Uptime": "Allumé depuis", "User": "Utilisateur", "Command": "Commande", "PID": "PID",
    # settings
    "Appearance": "Apparence", "Keyboard": "Clavier", "Language": "Langue", "Network": "Réseau",
    "Sound": "Son", "Display": "Affichage", "About": "À propos",
    "Style": "Style", "Dark": "Sombre", "Light": "Clair", "High contrast": "Contraste élevé",
    "Wallpaper": "Fond d’écran",
    "Keyboard layout": "Disposition du clavier",
    "Type here to test the layout": "Tapez ici pour tester la disposition",
    "Changes apply immediately.": "Les changements s’appliquent immédiatement.",
    "Changes apply to new windows.": "Les changements s’appliquent aux nouvelles fenêtres.",
    "Interface language": "Langue de l’interface",
    "The new language is used after you log out and back in.": "La nouvelle langue est utilisée après une nouvelle connexion.",
    "Log Out Now": "Se déconnecter maintenant",
    "Resolution": "Résolution", "Screen": "Écran",
    "In VirtualBox, resize the window and the screen follows.":
        "Dans VirtualBox, redimensionnez la fenêtre et l’écran suit.",
    "Output volume": "Volume de sortie", "Mute": "Couper le son",
    "System sounds": "Sons système",
    "Play a sound at startup and for alerts.": "Jouer un son au démarrage et pour les alertes.",
    "Play a sound at startup, for alerts and for notifications.":
        "Jouer un son au démarrage, pour les alertes et pour les notifications.",
    "No sound card was found.": "Aucune carte son n’a été trouvée.",
    "Password": "Mot de passe", "Unlock": "Déverrouiller", "Log In": "Se connecter",
    "Incorrect password. Try again.": "Mot de passe incorrect. Réessayez.",
    "Shut Down": "Éteindre", "Restart": "Redémarrer",
    "The password for the live session is “kiwi”.": "Le mot de passe de la session live est «\u202fkiwi\u202f».",
    "Accent colour": "Couleur d’accentuation", "Blue": "Bleu", "Teal": "Bleu canard", "Purple": "Violet",
    "Pink": "Rose", "Orange": "Orange", "Green": "Vert", "Graphite": "Graphite",
    "Add Picture…": "Ajouter une image…", "Choose a Picture": "Choisir une image",
    "Set as Wallpaper": "Définir comme fond d’écran", "Your picture": "Votre image",
    "Files and apps on the desktop": "Fichiers et apps sur le Bureau",
    "Shows what is in your Desktop folder.": "Affiche le contenu de votre dossier Bureau.",
    "Widgets": "Widgets", "Right-click the desktop to add a clock, calendar, notes…":
        "Clic droit sur le Bureau pour ajouter une horloge, un calendrier, des notes…",
    "Desktop": "Bureau",
    "Cosmic Cliffs": "Falaises cosmiques", "Milky Way": "Voie lactée", "Aurora": "Aurore", "Lagoon": "Lagon",
    "Status": "État", "Volume": "Volume", "Create": "Créer",
    "Connected": "Connecté", "Not connected": "Non connecté", "Wired": "Filaire",
    "IP address": "Adresse IP", "Gateway": "Passerelle", "DNS": "DNS", "Interface": "Interface",
    "Kiwi OS connects automatically when a network cable or a virtual network is available.":
        "Kiwi OS se connecte automatiquement dès qu’un câble ou un réseau virtuel est disponible.",
    "Version": "Version", "Kernel": "Noyau", "Disk": "Disque", "Machine": "Machine",
    "Running from": "Exécuté depuis", "memory (live)": "la mémoire (live)", "boot medium (live)": "le support de démarrage (live)",
    "installation disc": "le disque d’installation", "hard disk": "le disque dur",
    "used": "utilisé", "of": "sur",
}

_lang = os.environ.get("LANG", "en")


def is_french():
    return _lang.startswith("fr")


def _(text):
    """Translate an English UI string into the session language."""
    return _FR.get(text, text) if is_french() else text


def label_colon(text):
    """'Name:' in English, 'Nom :' in French (typographic spacing)."""
    return f"{_(text)}{NBSP}:" if is_french() else f"{_(text)}:"


# --------------------------------------------------------------------------
# Appearance
# --------------------------------------------------------------------------
def current_style():
    style = "dark"
    try:
        with open(os.path.join(CONFIG_DIR, "appearance.conf")) as f:
            for line in f:
                if line.startswith("KIWI_STYLE="):
                    style = line.split("=", 1)[1].strip() or "dark"
    except OSError:
        pass
    return style if style in TOKENS["themes"] else "dark"


def token(role):
    """Colour of a semantic role (e.g. 'accent', 'fg-muted') in the current style."""
    return TOKENS["themes"][current_style()][role]


def rgb(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def add_css(css):
    provider = Gtk.CssProvider()
    provider.load_from_data(css.encode())
    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)


# --------------------------------------------------------------------------
# Application scaffolding
# --------------------------------------------------------------------------
def run_app(window_cls, application_id, css=None):
    """Run a Gtk.Application whose main window is window_cls(app, files)."""
    import sys

    # The window's app_id (used by the Dock and the taskbar to find the app's
    # icon and name) comes from the program name: make it the application id.
    GLib.set_prgname(application_id)

    class _App(Gtk.Application):
        def __init__(self):
            super().__init__(application_id=application_id,
                             flags=Gio.ApplicationFlags.HANDLES_OPEN
                             | Gio.ApplicationFlags.NON_UNIQUE)

        def do_startup(self):
            Gtk.Application.do_startup(self)
            if css:
                add_css(css)

        def _show(self, files):
            win = window_cls(self, files)
            win.show_all()
            if edition() != "lite":
                fullscreen_button(win)
            if hasattr(win, "after_show"):
                win.after_show()

        def do_activate(self):
            self._show([])

        def do_open(self, files, n_files, hint):
            self._show([f.get_path() for f in files if f.get_path()])

    return _App().run(sys.argv)


def fullscreen_button(win):
    """Kiwi OS 2: the green title button makes the window full screen (like F11),
    the same as for the other apps' windows. Double-click on the title bar still
    makes the window as big as possible."""
    hb = win.get_titlebar()
    if not isinstance(hb, Gtk.HeaderBar) or not hb.get_show_close_button():
        return
    layout = hb.get_decoration_layout() or Gtk.Settings.get_default().props.gtk_decoration_layout or ""
    left, _sep, right = layout.partition(":")
    if "maximize" not in left.split(","):
        return
    keep = [b for b in left.split(",") if b and b != "maximize"]
    hb.set_decoration_layout(",".join(keep) + ":" + right)
    btn = Gtk.Button.new_from_icon_name("window-maximize-symbolic", Gtk.IconSize.MENU)
    btn.set_can_focus(False)
    btn.set_valign(Gtk.Align.CENTER)
    btn.set_tooltip_text(_("Full Screen"))
    for c in ("titlebutton", "maximize"):
        btn.get_style_context().add_class(c)

    def toggle(_b):
        state = win.get_window().get_state() if win.get_window() else 0
        if state & Gdk.WindowState.FULLSCREEN:
            win.unfullscreen()
        else:
            win.fullscreen()
    btn.connect("clicked", toggle)
    hb.pack_start(btn)
    hb.child_set_property(btn, "position", 0)
    btn.show()
    win.connect("window-state-event", _fullscreen_changed, hb)


def _fullscreen_changed(win, event, hb):
    """In full screen GTK hides the title bar, with the app's buttons in it. Put it
    in a bar that slides down while the pointer is at the top of the screen."""
    if not event.changed_mask & Gdk.WindowState.FULLSCREEN:
        return False
    full = bool(event.new_window_state & Gdk.WindowState.FULLSCREEN)
    st = getattr(win, "_kiwi_fs", None)
    if full and st is None:
        content = win.get_child()
        if content is None:
            return False
        # (a placeholder, not None: removing the title bar would recreate the window)
        win.set_titlebar(Gtk.Box())
        win.remove(content)
        overlay = Gtk.Overlay()
        overlay.add(content)
        rev = Gtk.Revealer(transition_type=Gtk.RevealerTransitionType.SLIDE_DOWN,
                           transition_duration=180, valign=Gtk.Align.START)
        rev.add(hb)
        edge = Gtk.EventBox(valign=Gtk.Align.START, height_request=3)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, valign=Gtk.Align.START)
        box.add(edge)
        box.add(rev)
        ebox = Gtk.EventBox(valign=Gtk.Align.START)
        ebox.add(box)
        ebox.add_events(Gdk.EventMask.ENTER_NOTIFY_MASK | Gdk.EventMask.LEAVE_NOTIFY_MASK)
        timer = [0]

        def show(*_a):
            if timer[0]:
                GLib.source_remove(timer[0])
                timer[0] = 0
            rev.set_reveal_child(True)
            return False

        def hide_soon(_w, ev):
            if ev.detail == Gdk.NotifyType.INFERIOR:
                return False

            def hide():
                timer[0] = 0
                rev.set_reveal_child(False)
                return False
            if timer[0]:
                GLib.source_remove(timer[0])
            timer[0] = GLib.timeout_add(600, hide)
            return False
        ebox.connect("enter-notify-event", show)
        ebox.connect("leave-notify-event", hide_soon)
        overlay.add_overlay(ebox)
        win.add(overlay)
        overlay.show_all()
        hb.show()
        win._kiwi_fs = (overlay, content, rev, box)
    elif not full and st is not None:
        overlay, content, rev, box = st
        win._kiwi_fs = None
        rev.remove(hb)
        overlay.remove(content)
        win.remove(overlay)
        win.add(content)
        win.set_titlebar(hb)
        hb.show()
    return False


def spawn(*argv, cwd=None):
    """Start a program detached from the current app."""
    try:
        subprocess.Popen(list(argv), cwd=cwd, start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except OSError:
        return False


def message(parent, title, text=None, kind=Gtk.MessageType.ERROR):
    dlg = Gtk.MessageDialog(transient_for=parent, modal=True, message_type=kind,
                            buttons=Gtk.ButtonsType.CLOSE, text=title)
    if text:
        dlg.format_secondary_text(text)
    dlg.run()
    dlg.destroy()


def error_dialog(parent, title, text=None):
    message(parent, title, text)


def confirm(parent, title, text, action_label, destructive=False):
    dlg = Gtk.MessageDialog(transient_for=parent, modal=True,
                            message_type=Gtk.MessageType.QUESTION, text=title)
    dlg.format_secondary_text(text)
    dlg.add_button(_("Cancel"), Gtk.ResponseType.CANCEL)
    btn = dlg.add_button(action_label, Gtk.ResponseType.OK)
    btn.get_style_context().add_class("destructive-action" if destructive else "suggested-action")
    ok = dlg.run() == Gtk.ResponseType.OK
    dlg.destroy()
    return ok


def ask_text(parent, title, label, initial="", action=None):
    dlg = Gtk.Dialog(title=title, transient_for=parent, modal=True, use_header_bar=True)
    dlg.add_button(_("Cancel"), Gtk.ResponseType.CANCEL)
    ok = dlg.add_button(action or _("Apply"), Gtk.ResponseType.OK)
    ok.get_style_context().add_class("suggested-action")
    dlg.set_default_response(Gtk.ResponseType.OK)
    box = dlg.get_content_area()
    box.set_spacing(8)
    box.set_border_width(16)
    lbl = Gtk.Label(label=label, xalign=0)
    lbl.get_style_context().add_class("dim-label")
    box.add(lbl)
    entry = Gtk.Entry(text=initial, activates_default=True, width_chars=32)
    box.add(entry)
    dlg.show_all()
    resp = dlg.run()
    text = entry.get_text().strip()
    dlg.destroy()
    return text if resp == Gtk.ResponseType.OK and text else None


def human_size(n):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1000 or unit == "TB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1000.0
    return str(n)


def icon_button(icon_name, tooltip, callback, *args):
    b = Gtk.Button.new_from_icon_name(icon_name, Gtk.IconSize.BUTTON)
    b.set_tooltip_text(tooltip)
    b.connect("clicked", lambda *_a: callback(*args))
    return b


def heading(text, css="heading"):
    lbl = Gtk.Label(label=text, xalign=0)
    lbl.get_style_context().add_class(css)
    return lbl


def dim(text, wrap=True):
    lbl = Gtk.Label(label=text, xalign=0, wrap=wrap)
    lbl.get_style_context().add_class("dim-label")
    return lbl


# --------------------------------------------------------------------------
# Full-screen surfaces (login, lock): wallpaper backdrop, clock, password check
# --------------------------------------------------------------------------
def wallpaper_file(style=None):
    try:
        path = subprocess.run(["kiwi-appearance", "--wallpaper-file"], capture_output=True,
                              text=True, timeout=3).stdout.strip()
        if path and os.path.exists(path):
            return path
    except (OSError, subprocess.SubprocessError):
        pass
    return "/usr/share/backgrounds/kiwi/slate-dark-1080p.jpg"


class Backdrop(Gtk.DrawingArea):
    """The wallpaper, scaled to cover the area, under a dark scrim for legibility."""

    def __init__(self, path=None, scrim=0.55):
        super().__init__()
        self.scrim = scrim
        self.source = None
        self.cache = None
        try:
            self.source = GdkPixbuf.Pixbuf.new_from_file(path or wallpaper_file())
        except GLib.Error:
            pass
        self.connect("draw", self.on_draw)

    def on_draw(self, _w, cr):
        w, h = self.get_allocated_width(), self.get_allocated_height()
        r, g, b = rgb(TOKENS["palette"]["gray-950"])
        cr.set_source_rgb(r, g, b)
        cr.paint()
        if self.source:
            if not self.cache or self.cache[0] != (w, h):
                sw, sh = self.source.get_width(), self.source.get_height()
                scale = max(w / sw, h / sh)
                pb = self.source.scale_simple(int(sw * scale) + 1, int(sh * scale) + 1,
                                              GdkPixbuf.InterpType.BILINEAR)
                self.cache = ((w, h), pb)
            pb = self.cache[1]
            Gdk.cairo_set_source_pixbuf(cr, pb, (w - pb.get_width()) / 2, (h - pb.get_height()) / 2)
            cr.paint()
        cr.set_source_rgba(r, g, b, self.scrim)
        cr.paint()
        return False


def clock_texts():
    """(time, date) strings in the session language."""
    import time as _t
    now = _t.localtime()
    hm = _t.strftime("%H:%M", now)
    if is_french():
        days = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
        months = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
                  "septembre", "octobre", "novembre", "décembre"]
        date = f"{days[now.tm_wday].capitalize()} {now.tm_mday} {months[now.tm_mon - 1]}"
    else:
        date = _t.strftime("%A %-d %B", now)
    return hm, date


# --------------------------------------------------------------------------
# Editions: "lite" (Buildroot live system) and "full" (Kiwi OS 2, Debian)
# --------------------------------------------------------------------------
def edition():
    try:
        with open("/etc/kiwi/edition") as f:
            return f.read().strip() or "lite"
    except OSError:
        return "lite"


def power_command(action):
    """Command line that shuts down ("poweroff") or restarts ("reboot") the computer."""
    if os.path.isdir("/run/systemd/system"):
        return ["systemctl", action]
    return ["sudo", action]


def pam_authenticate(user, password, service="kiwi-lock"):
    """Check a password with PAM (Kiwi OS 2). Pure ctypes, no extra module needed."""
    import ctypes
    import ctypes.util

    class PamMessage(ctypes.Structure):
        _fields_ = [("msg_style", ctypes.c_int), ("msg", ctypes.c_char_p)]

    class PamResponse(ctypes.Structure):
        _fields_ = [("resp", ctypes.c_void_p), ("resp_retcode", ctypes.c_int)]

    conv_func = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int,
                                 ctypes.POINTER(ctypes.POINTER(PamMessage)),
                                 ctypes.POINTER(ctypes.POINTER(PamResponse)), ctypes.c_void_p)

    class PamConv(ctypes.Structure):
        _fields_ = [("conv", conv_func), ("appdata_ptr", ctypes.c_void_p)]

    try:
        libpam = ctypes.CDLL(ctypes.util.find_library("pam"))
        libc = ctypes.CDLL(ctypes.util.find_library("c"))
    except OSError:
        return False
    libc.calloc.restype = ctypes.c_void_p
    libc.calloc.argtypes = [ctypes.c_size_t, ctypes.c_size_t]
    libc.strdup.restype = ctypes.c_void_p
    libc.strdup.argtypes = [ctypes.c_char_p]
    secret = password.encode()

    def converse(n, messages, response, _data):
        addr = libc.calloc(n, ctypes.sizeof(PamResponse))
        if not addr:
            return 5                                   # PAM_BUF_ERR
        replies = ctypes.cast(addr, ctypes.POINTER(PamResponse))
        for i in range(n):
            if messages[i].contents.msg_style in (1, 2):   # PAM_PROMPT_ECHO_OFF / _ON
                replies[i].resp = libc.strdup(secret)
        response[0] = replies
        return 0

    callback = conv_func(converse)
    conv = PamConv(callback, None)
    handle = ctypes.c_void_p()
    libpam.pam_start.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.POINTER(PamConv),
                                 ctypes.POINTER(ctypes.c_void_p)]
    libpam.pam_authenticate.argtypes = [ctypes.c_void_p, ctypes.c_int]
    libpam.pam_end.argtypes = [ctypes.c_void_p, ctypes.c_int]
    if libpam.pam_start(service.encode(), user.encode(), ctypes.byref(conv), ctypes.byref(handle)) != 0:
        return False
    result = libpam.pam_authenticate(handle, 0)
    libpam.pam_end(handle, result)
    return result == 0


def check_password(password, user=None):
    """True if `password` is correct (PAM on Kiwi OS 2, the setuid kiwi-checkpass helper on Lite)."""
    if not os.path.exists("/usr/libexec/kiwi/kiwi-checkpass"):
        import pwd
        return pam_authenticate(user or pwd.getpwuid(os.getuid()).pw_name, password)
    cmd = ["/usr/libexec/kiwi/kiwi-checkpass"] + ([user] if user else [])
    try:
        r = subprocess.run(cmd, input=password + "\n", text=True, timeout=10,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return r.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


FULLSCREEN_CSS = """
.kiwi-clock { font-size: 72px; font-weight: 300; color: #FFFFFF; font-feature-settings: "tnum"; }
.kiwi-date { font-size: 18px; color: rgba(255, 255, 255, 0.85); }
.kiwi-name { font-size: 18px; font-weight: 600; color: #FFFFFF; }
.kiwi-hint { font-size: 12px; color: rgba(255, 255, 255, 0.75); }
.kiwi-error { font-size: 13px; color: %(error)s; }
.kiwi-panel { background-color: rgba(15, 17, 20, 0.72); border: 1px solid rgba(255, 255, 255, 0.10);
              border-radius: 12px; padding: 28px 32px; }
.kiwi-panel entry { min-height: 36px; min-width: 260px; }
.kiwi-panel button.suggested-action { min-height: 36px; }
.kiwi-bar button { background: transparent; border: none; color: #FFFFFF; padding: 6px 12px; }
.kiwi-bar button:hover { background-color: rgba(255, 255, 255, 0.10); }
.kiwi-bar label, .kiwi-bar combobox { color: #FFFFFF; }
""" % {"error": TOKENS["themes"]["dark"]["error"]}


def avatar(name, size=72):
    """A neutral circle with the user's initial."""
    area = Gtk.DrawingArea()
    area.set_size_request(size, size)
    initial = (name[:1] or "?").upper()

    def draw(_w, cr):
        import math
        import cairo
        r, g, b = rgb(TOKENS["palette"]["gray-600"])
        cr.set_source_rgb(r, g, b)
        cr.arc(size / 2, size / 2, size / 2, 0, 2 * math.pi)
        cr.fill()
        cr.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(size * 0.40)
        ext = cr.text_extents(initial)
        cr.set_source_rgb(1, 1, 1)
        cr.move_to(size / 2 - ext.width / 2 - ext.x_bearing, size / 2 - ext.height / 2 - ext.y_bearing)
        cr.show_text(initial)
        return False
    area.connect("draw", draw)
    return area
