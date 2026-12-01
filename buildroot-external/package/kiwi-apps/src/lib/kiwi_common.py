# SPDX-License-Identifier: MIT
"""Shared helpers for the Kiwi OS desktop apps (GTK3)."""

import os
import subprocess

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk  # noqa: E402,F401

KIWI_GREEN = "#8EE000"
CONFIG_DIR = os.path.join(GLib.get_user_config_dir(), "kiwi")

# --------------------------------------------------------------------------
# Tiny i18n: English source strings, French translations.
# --------------------------------------------------------------------------
_FR = {
    # common
    "Open": "Ouvrir", "Save": "Enregistrer", "Save As…": "Enregistrer sous…",
    "Cancel": "Annuler", "Close": "Fermer", "Apply": "Appliquer",
    "Delete": "Supprimer", "Rename": "Renommer", "New Folder": "Nouveau dossier",
    "Copy": "Copier", "Cut": "Couper", "Paste": "Coller", "Properties": "Propriétés",
    "Back": "Précédent", "Forward": "Suivant", "Up": "Parent", "Home": "Dossier personnel",
    "Refresh": "Actualiser", "Show hidden files": "Afficher les fichiers cachés",
    "Open Terminal Here": "Ouvrir un terminal ici", "Name": "Nom", "Size": "Taille",
    "Error": "Erreur", "Quit": "Quitter", "Search": "Rechercher", "Find": "Rechercher",
    "Open With Text Editor": "Ouvrir avec l'éditeur de texte",
    # apps
    "Files": "Fichiers", "Text Editor": "Éditeur de texte", "Image Viewer": "Visionneuse d'images",
    "Calculator": "Calculatrice", "System Monitor": "Moniteur système", "Settings": "Paramètres",
    "Welcome": "Bienvenue", "Terminal": "Terminal", "Web Browser": "Navigateur web",
    # files
    "Folder name:": "Nom du dossier :", "New name:": "Nouveau nom :",
    "Delete permanently?": "Supprimer définitivement ?",
    "items": "éléments", "Places": "Emplacements", "Documents": "Documents",
    "Downloads": "Téléchargements", "Pictures": "Images", "File System": "Système de fichiers",
    "Temporary files": "Fichiers temporaires",
    # editor
    "Untitled": "Sans titre", "Unsaved changes": "Modifications non enregistrées",
    "Save changes before closing?": "Enregistrer les modifications avant de fermer ?",
    "Close without saving": "Fermer sans enregistrer", "New": "Nouveau",
    "Line": "Ligne", "Column": "Colonne", "Word wrap": "Retour à la ligne",
    # viewer
    "Zoom In": "Zoom avant", "Zoom Out": "Zoom arrière", "Best Fit": "Ajuster",
    "Rotate": "Pivoter", "Previous": "Précédente", "Next": "Suivante",
    "Open an image to start": "Ouvrez une image pour commencer", "Images": "Images",
    # monitor
    "CPU": "Processeur", "Memory": "Mémoire", "Processes": "Processus", "End Process": "Terminer le processus",
    "Uptime": "Temps de fonctionnement", "User": "Utilisateur", "Command": "Commande",
    # settings
    "Keyboard": "Clavier", "Language": "Langue", "Display": "Affichage", "About": "À propos",
    "Keyboard layout": "Disposition du clavier",
    "Type here to test the layout": "Tapez ici pour tester la disposition",
    "The new layout is active immediately.": "La nouvelle disposition est active immédiatement.",
    "Interface language": "Langue de l'interface",
    "Log out to apply the new language.": "Déconnectez-vous pour appliquer la nouvelle langue.",
    "Log Out Now": "Se déconnecter maintenant", "Resolution": "Résolution",
    "Output": "Sortie", "In VirtualBox, simply resize the VM window.":
        "Dans VirtualBox, redimensionnez simplement la fenêtre de la VM.",
    "Layout applied": "Disposition appliquée",
    # welcome
    "Welcome to Kiwi OS": "Bienvenue dans Kiwi OS",
    "A tiny, fast, friendly Linux desktop.": "Un bureau Linux minuscule, rapide et convivial.",
    "Show this window at startup": "Afficher cette fenêtre au démarrage",
    "Keyboard & Language": "Clavier et langue", "Let's go!": "C'est parti !",
    "Open Terminal": "Ouvrir un terminal",
}

_lang = os.environ.get("LANG", "en")


def is_french():
    return _lang.startswith("fr")


def _(text):
    """Translate an English UI string."""
    if is_french():
        return _FR.get(text, text)
    return text


# --------------------------------------------------------------------------
# Styling
# --------------------------------------------------------------------------
_CSS = b"""
.kiwi-title { font-size: 22px; font-weight: bold; color: #8EE000; }
.kiwi-subtitle { font-size: 13px; color: #b8bec3; }
.kiwi-big { font-size: 28px; font-family: "DejaVu Sans Mono"; }
.kiwi-mono { font-family: "DejaVu Sans Mono"; }
.kiwi-card { background: #26292b; border-radius: 8px; padding: 12px; }
.kiwi-accent { color: #8EE000; }
.calc-display { font-size: 30px; font-family: "DejaVu Sans Mono"; padding: 10px; }
.calc-expr { font-size: 13px; color: #9aa1a7; font-family: "DejaVu Sans Mono"; }
.calc-op { color: #8EE000; font-weight: bold; }
.calc-eq { background-image: none; background-color: #8EE000; color: #15170f; font-weight: bold; }
"""


def apply_css():
    provider = Gtk.CssProvider()
    provider.load_from_data(_CSS)
    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)


def run_app(window_cls, application_id):
    """Run a Gtk.Application whose main window is window_cls(app, files)."""
    import sys

    class _App(Gtk.Application):
        def __init__(self):
            super().__init__(application_id=application_id,
                             flags=Gio.ApplicationFlags.HANDLES_OPEN
                             | Gio.ApplicationFlags.NON_UNIQUE)

        def do_startup(self):
            Gtk.Application.do_startup(self)
            apply_css()

        def _show(self, files):
            win = window_cls(self, files)
            win.show_all()
            if hasattr(win, "after_show"):
                win.after_show()

        def do_activate(self):
            self._show([])

        def do_open(self, files, n_files, hint):
            self._show([f.get_path() for f in files if f.get_path()])

    return _App().run(sys.argv)


def spawn(*argv, cwd=None):
    """Start a program detached from the current app."""
    try:
        subprocess.Popen(list(argv), cwd=cwd, start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except OSError:
        return False


def error_dialog(parent, message, secondary=None):
    dlg = Gtk.MessageDialog(transient_for=parent, modal=True,
                            message_type=Gtk.MessageType.ERROR,
                            buttons=Gtk.ButtonsType.CLOSE, text=message)
    if secondary:
        dlg.format_secondary_text(secondary)
    dlg.run()
    dlg.destroy()


def ask_text(parent, title, label, initial=""):
    dlg = Gtk.Dialog(title=title, transient_for=parent, modal=True)
    dlg.add_buttons(_("Cancel"), Gtk.ResponseType.CANCEL, _("Apply"), Gtk.ResponseType.OK)
    dlg.set_default_response(Gtk.ResponseType.OK)
    box = dlg.get_content_area()
    box.set_spacing(8)
    box.set_border_width(12)
    box.add(Gtk.Label(label=label, xalign=0))
    entry = Gtk.Entry(text=initial, activates_default=True)
    box.add(entry)
    dlg.show_all()
    resp = dlg.run()
    text = entry.get_text().strip()
    dlg.destroy()
    return text if resp == Gtk.ResponseType.OK and text else None


def human_size(n):
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if n < 1024 or unit == "TiB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024.0
    return str(n)


def header_bar(window, title, subtitle=None):
    hb = Gtk.HeaderBar(title=title, show_close_button=True)
    if subtitle:
        hb.set_subtitle(subtitle)
    window.set_titlebar(hb)
    return hb


def icon_button(icon_name, tooltip, callback, *args):
    b = Gtk.Button.new_from_icon_name(icon_name, Gtk.IconSize.BUTTON)
    b.set_tooltip_text(tooltip)
    b.connect("clicked", lambda *_a: callback(*args))
    return b
