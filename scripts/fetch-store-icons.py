#!/usr/bin/env python3
"""Download the 128 px icon of every Kiwi Store app from Flathub's public API.

    python3 scripts/fetch-store-icons.py

Writes debian/overlay/usr/share/kiwi/store/icons/<app id>.png. The icons belong
to their projects; Kiwi Store shows them only to identify the apps.
"""
import json
import os
import sys
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
STORE = os.path.join(ROOT, "debian/overlay/usr/share/kiwi/store")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "kiwios-store-icons/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def main():
    catalog = json.load(open(os.path.join(STORE, "catalog.json")))
    out = os.path.join(STORE, "icons")
    os.makedirs(out, exist_ok=True)
    failed = []
    for app in catalog["apps"]:
        ref = app.get("ref") or app.get("icon_ref")
        if not ref:
            # not on Flathub: the icon was taken from the Debian package by hand
            print(f"  {app['id']:16} kept (no Flathub icon)")
            continue
        try:
            info = json.loads(get(f"https://flathub.org/api/v2/appstream/{ref}"))
            icons = [i for i in info.get("icons", []) if i.get("width") == 128 and not i.get("scale")]
            url = icons[0]["url"] if icons else info["icon"]
            data = get(url)
            if not data.startswith(b"\x89PNG"):
                raise ValueError("not a PNG")
            with open(os.path.join(out, app["id"] + ".png"), "wb") as f:
                f.write(data)
            print(f"  {app['id']:16} {len(data) // 1024} KB")
        except Exception as e:  # noqa: BLE001
            failed.append(app["id"])
            print(f"  {app['id']:16} FAILED: {e}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
