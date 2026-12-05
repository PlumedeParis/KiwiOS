#!/bin/bash
#
# Kiwi OS 2 - customise the Debian system. Runs inside the image (chroot),
# with the repository mounted read-only at /kiwi-src. Called by debian/build.sh.
#
set -euo pipefail
SRC=/kiwi-src
LITE=$SRC/buildroot-external/overlay          # shared design files (themes, wallpapers...)
APPS=$SRC/buildroot-external/package/kiwi-apps/src
FULL=$SRC/debian/overlay                      # files specific to Kiwi OS 2
VERSION="${KIWI_VERSION:?}"
export DEBIAN_FRONTEND=noninteractive

step() { printf '  - %s\n' "$*"; }

# copy a directory tree, owned by root, keeping only the mode bits
put() { cp -rT --no-preserve=ownership --preserve=mode "$1" "$2"; }

# apt's proxy settings (build machines only) come from mmdebstrap's apt.conf.d file
apt_get() { apt-get -q -y "$@"; }

# ------------------------------------------------------------------ slimming
# Kiwi OS 2 runs in a virtual machine: leave out what only real hardware or
# other languages need. dpkg skips these paths now and on every update.
step "slimming"
kmods='kernel/drivers/net/wireless kernel/drivers/net/wwan kernel/drivers/bluetooth kernel/drivers/media
kernel/drivers/infiniband kernel/drivers/staging kernel/drivers/iio kernel/drivers/comedi kernel/drivers/mtd
kernel/drivers/isdn kernel/drivers/gpu/drm/amd kernel/drivers/gpu/drm/radeon kernel/drivers/gpu/drm/nouveau
kernel/drivers/gpu/drm/i915 kernel/drivers/gpu/drm/xe kernel/net/bluetooth kernel/net/mac80211
kernel/net/wireless kernel/sound/soc'
{
	echo "# Kiwi OS: no translations except English and French, no manuals"
	echo "path-exclude=/usr/share/locale/*"
	echo "path-include=/usr/share/locale/locale.alias"
	echo "path-include=/usr/share/locale/en*"
	echo "path-include=/usr/share/locale/fr*"
	echo "path-exclude=/usr/share/man/*"
	echo "path-exclude=/usr/share/info/*"
	echo "path-exclude=/usr/share/doc/*"
	echo "path-include=/usr/share/doc/*/copyright"
	echo "path-exclude=/usr/share/help/*"
	echo "path-include=/usr/share/help/C/*"
	echo "path-include=/usr/share/help/fr/*"
	echo "# Kiwi OS: no drivers for hardware a virtual machine does not have"
	for d in $kmods; do echo "path-exclude=/usr/lib/modules/*/$d/*"; done
} > /etc/dpkg/dpkg.cfg.d/kiwi-slim
# Kiwi Store games: only their main entry in the Start menu (Freedoom starts
# Crispy Doom itself; Heretic, Hexen and Strife need game files Kiwi OS has not)
cat > /etc/dpkg/dpkg.cfg.d/kiwi-menu <<'EOF'
path-exclude=/usr/share/applications/io.github.fabiangreffrath.*.desktop
path-exclude=/usr/share/applications/screensavers/io.github.fabiangreffrath.*
EOF
# the same for what the base system already installed
find /usr/share/locale -mindepth 1 -maxdepth 1 ! -name locale.alias ! -name 'en*' ! -name 'fr*' -exec rm -rf {} +
rm -rf /usr/share/man/* /usr/share/info/*
find /usr/share/doc -mindepth 1 ! -type d ! -name copyright -delete 2>/dev/null || true
for d in $kmods; do rm -rf /usr/lib/modules/*/"$d"; done
for k in /usr/lib/modules/*/; do depmod "$(basename "$k")"; done

# ------------------------------------------------------------------ packages
step "packages"
pkgs=$(sed -e 's/#.*//' -e 's/[[:space:]]//g' "$SRC/debian/packages.list" | grep -v '^$' | tr '\n' ' ')
cat > /etc/apt/sources.list.d/fasttrack.sources <<'EOF'
# VirtualBox guest tools for Debian (https://fasttrack.debian.net)
Types: deb
URIs: https://fasttrack.debian.net/debian-fasttrack
Suites: trixie-fasttrack trixie-backports-staging
Components: main contrib
Signed-By: /usr/share/keyrings/debian-fasttrack-archive-keyring.gpg
EOF
ft_key=$(dpkg -L fasttrack-archive-keyring | grep -m1 -E '\.(gpg|pgp|asc)$')
sed -i "s|^Signed-By: .*|Signed-By: $ft_key|" /etc/apt/sources.list.d/fasttrack.sources
apt_get update
# shellcheck disable=SC2086
# not needed in a virtual machine (all only recommended by other packages):
# video decoding drivers for real GPUs, Vulkan, wireless firmware, Perl.
apt_get install $pkgs virtualbox-guest-utils virtualbox-guest-x11 modemmanager- \
	va-driver-all- intel-media-va-driver- mesa-va-drivers- mesa-vulkan-drivers- \
	firmware-ath9k-htc- firmware-carl9170- perl-
for f in /etc/pam.d/login /usr/sbin/greetd /usr/bin/firefox-esr /usr/bin/flatpak \
         /usr/lib/x86_64-linux-gnu/libgtk-session-lock.so.0 /usr/lib/x86_64-linux-gnu/libgtk-layer-shell.so.0; do
	[ -e "$f" ] || { echo "missing after install: $f" >&2; exit 1; }
done
step "window animations (labwc)"
bash "$SRC/debian/labwc/build-labwc.sh" >/dev/null
apt_get autoremove --purge
apt-get clean

# ------------------------------------------------------------------ identity
step "identity"
mkdir -p /etc/kiwi
echo "$VERSION" > /etc/kiwi/version
echo full > /etc/kiwi/edition
if [ ! -e /usr/lib/os-release.debian ]; then
	dpkg-divert --quiet --local --rename --divert /usr/lib/os-release.debian --add /usr/lib/os-release
fi
cat > /usr/lib/os-release <<EOF
PRETTY_NAME="Kiwi OS $VERSION"
NAME="Kiwi OS"
VERSION_ID="$VERSION"
VERSION="$VERSION"
VERSION_CODENAME=trixie
DEBIAN_VERSION_FULL=$(cat /etc/debian_version)
ID=kiwios
ID_LIKE=debian
HOME_URL="https://github.com/PlumedeParis/KiwiOS"
SUPPORT_URL="https://github.com/PlumedeParis/KiwiOS"
BUG_REPORT_URL="https://github.com/PlumedeParis/KiwiOS/issues"
LOGO=kiwi-logo
EOF
ln -sf ../usr/lib/os-release /etc/os-release
printf '\n  \033[1;38;2;111;155;255mKiwi OS %s\033[0m  (\\l)\n\n' "$VERSION" > /etc/issue
echo "Kiwi OS $VERSION" > /etc/issue.net
echo kiwi > /etc/hostname
cat > /etc/hosts <<'EOF'
127.0.0.1	localhost
127.0.1.1	kiwi
::1		localhost ip6-localhost ip6-loopback
ff02::1		ip6-allnodes
ff02::2		ip6-allrouters
EOF

# ------------------------------------------------------------------ language
step "languages"
sed -i -E 's/^# *(en_US.UTF-8|fr_FR.UTF-8|en_GB.UTF-8) UTF-8/\1 UTF-8/' /etc/locale.gen
locale-gen >/dev/null
echo 'LANG=en_US.UTF-8' > /etc/default/locale
cat > /etc/default/keyboard <<'EOF'
XKBMODEL="pc105"
XKBLAYOUT="us"
XKBVARIANT=""
XKBOPTIONS=""
BACKSPACE="guess"
EOF
ln -sf /usr/share/zoneinfo/Etc/UTC /etc/localtime
echo Etc/UTC > /etc/timezone

# ------------------------------------------------------------------ Kiwi files
step "Kiwi OS design, apps and settings"
put "$LITE/usr/share/kiwi" /usr/share/kiwi
put "$LITE/usr/share/backgrounds" /usr/share/backgrounds
put "$LITE/usr/share/themes" /usr/share/themes
put "$LITE/usr/share/sounds" /usr/share/sounds
put "$LITE/usr/share/fonts/kiwi-icons" /usr/share/fonts/kiwi-icons
put "$LITE/usr/share/icons/default" /usr/share/icons/default
put "$LITE/etc/xdg" /etc/xdg
install -m 0644 "$LITE/etc/fonts/local.conf" /etc/fonts/local.conf
install -D -m 0644 "$LITE/etc/gtk-3.0/settings.ini" /etc/gtk-3.0/settings.ini
install -m 0644 "$LITE/usr/share/applications/foot.desktop" /usr/share/applications/foot.desktop
# Start menu: hide technical entries and call the browser "Firefox". Copies in
# /usr/local/share/applications take precedence and survive package updates.
install -d /usr/local/share/applications
for f in footclient foot-server htop; do
	[ -f "/usr/share/applications/$f.desktop" ] || continue
	sed '/^\[Desktop Entry\]/a NoDisplay=true' "/usr/share/applications/$f.desktop" \
		> "/usr/local/share/applications/$f.desktop"
done
sed -e 's/^Name=Firefox ESR$/Name=Firefox/' -e 's/^Name\[\(.*\)\]=Firefox ESR$/Name[\1]=Firefox/' \
	-e '/^X-GNOME-FullName/d' \
	/usr/share/applications/firefox-esr.desktop > /usr/local/share/applications/firefox-esr.desktop
for f in kiwi-appearance kiwi-l10n kiwi-pin kiwi-kbd-indicator kiwi-network-status kiwi-info \
         kiwi-autoresize kiwi-launcher; do
	install -m 0755 "$LITE/usr/bin/$f" "/usr/bin/$f"
done
install -d /usr/lib/kiwi
install -m 0644 "$APPS"/lib/*.py /usr/lib/kiwi/
find "$APPS/bin" -maxdepth 1 -type f -exec install -m 0755 -t /usr/bin/ {} +
install -m 0644 "$APPS"/applications/*.desktop /usr/share/applications/
for d in "$APPS"/icons/*; do
	install -d "/usr/share/icons/hicolor/$(basename "$d")/apps"
	install -m 0644 "$d"/* "/usr/share/icons/hicolor/$(basename "$d")/apps/"
done
# Kiwi OS 2 files replace the shared ones where both exist
put "$FULL" /
chmod 0755 /usr/bin/kiwi-* /usr/libexec/kiwi/*
# official plugins (installed from the Kiwi Store; see docs/PLUGINS.md)
find /usr/share/kiwi/plugins -type f ! -name '*.json' -exec chmod 0755 {} +
install -d -m 0755 /var/lib/kiwi/plugins
chmod 0440 /etc/sudoers.d/kiwi
# traffic-light window buttons for every Kiwi window theme
for t in /usr/share/themes/Kiwi*/openbox-3; do
	ln -sf /usr/share/kiwi/theme/buttons/*.svg "$t/"
done
# the first-run screens of the live edition are replaced by kiwi-oobe
rm -f /usr/share/applications/org.kiwios.Setup.desktop
find /usr/lib/kiwi /usr/libexec/kiwi /usr/bin -name '__pycache__' -prune -exec rm -rf {} +
# Python compiles a program's main file again at every start (only imported files are
# kept compiled). So each Kiwi app's code moves to /usr/lib/kiwi/apps, and the command
# in /usr/bin becomes a 4-line starter that runs the compiled copy: apps open faster.
install -d /usr/lib/kiwi/apps
for f in /usr/bin/kiwi-* /usr/libexec/kiwi/*; do
	head -c 64 "$f" | head -n1 | grep -q '^#!/usr/bin/\(env \)\?python3' || continue
	mod="$(basename "$f" | tr -- '-.' '__')"
	if [ -e "/usr/lib/kiwi/apps/$mod.py" ] || [ -e "/usr/lib/kiwi/$mod.py" ]; then
		echo "two programs named $mod" >&2; exit 1
	fi
	install -m 0644 "$f" "/usr/lib/kiwi/apps/$mod.py"
	cat > "$f" <<EOT
#!/usr/bin/python3
# Kiwi OS: runs /usr/lib/kiwi/apps/$mod.py, compiled ahead of time so it starts faster
import runpy, sys
sys.path.insert(1, "/usr/lib/kiwi/apps")
runpy.run_module("$mod", run_name="__main__")
EOT
done
# compile the Kiwi apps once now, so they do not do it at every start
python3 -m compileall -q /usr/lib/kiwi >/dev/null

# Debian's default .bashrc with the Kiwi prompt
cat >> /etc/skel/.bashrc <<'EOF'

# Kiwi OS prompt: muted user@host, accent directory
PS1='\[\e[38;2;139;146;156m\]\u@\h\[\e[0m\] \[\e[38;2;111;155;255m\]\w\[\e[0m\] \$ '
EOF

# ------------------------------------------------------------------ services
step "services"
mkdir -p /var/lib/kiwi
install -d -o _greetd -g _greetd -m 0750 /var/lib/kiwi/oobe
systemctl enable greetd.service NetworkManager.service systemd-timesyncd.service \
	zramswap.service kiwi-ready.service >/dev/null
systemctl set-default graphical.target >/dev/null
systemctl disable getty@tty1.service >/dev/null 2>&1 || true
# greetd draws on tty1; no text login prompt behind it
systemctl mask getty@tty1.service >/dev/null
# NetworkManager manages every interface
sed -i 's/^managed=false/managed=true/' /etc/NetworkManager/NetworkManager.conf
: > /etc/network/interfaces 2>/dev/null || true
printf 'ALGO=zstd\nPERCENT=50\n' > /etc/default/zramswap
# nothing on the desktop needs the network before it starts
systemctl disable NetworkManager-wait-online.service >/dev/null 2>&1 || true
# disk checks for LVM volumes, which Kiwi OS does not use
systemctl disable e2scrub_reap.service e2scrub_all.timer >/dev/null 2>&1 || true
# Wi-Fi: a virtual machine has none (its drivers are left out above), so do not start
# the Wi-Fi service at every boot; leftover links of the modem service, which is not installed
systemctl disable wpa_supplicant.service >/dev/null 2>&1 || true
find /etc/systemd/system -xtype l -name 'ModemManager.service' -delete
rm -f /etc/systemd/system/dbus-org.freedesktop.ModemManager1.service
# when memory is really full, close the biggest web tab or app before the
# whole desktop freezes (never the desktop itself)
cat > /etc/default/earlyoom <<'EOT'
EARLYOOM_ARGS="-r 0 -m 4 -s 10 -n --avoid ^(labwc|greetd|kiwi-greeter|waybar|Xwayland|pipewire|wireplumber|kiwi-dock|systemd)$ --prefer ^(Isolated|Web.Content|chromium|chrome|electron)"
EOT
systemctl enable earlyoom.service >/dev/null

# ------------------------------------------------------------------ apps setup
step "Firefox"
install -d /usr/lib/firefox-esr/distribution /etc/firefox-esr/policies
ln -sf /etc/firefox/policies/policies.json /usr/lib/firefox-esr/distribution/policies.json
ln -sf /etc/firefox/policies/policies.json /etc/firefox-esr/policies/policies.json

step "Flathub"
flatpak remote-add --system --if-not-exists flathub /usr/share/kiwi/store/flathub.flatpakrepo

step "boot splash"
plymouth-set-default-theme kiwi
printf 'COMPRESS=zstd\n' > /etc/initramfs-tools/conf.d/kiwi-compress

# ------------------------------------------------------------------ caches
step "caches"
fc-cache -f >/dev/null
gtk-update-icon-cache -q -f -t /usr/share/icons/hicolor || true
gtk-update-icon-cache -q -f -t /usr/share/icons/Adwaita || true
update-desktop-database -q /usr/share/applications || true
update-mime-database /usr/share/mime || true
glib-compile-schemas /usr/share/glib-2.0/schemas || true
update-initramfs -u -k all

# ------------------------------------------------------------------ clean up
step "clean up"
apt-get clean
rm -rf /var/lib/apt/lists/* /var/cache/apt/*.bin /var/cache/debconf/*-old /var/lib/dpkg/*-old
rm -rf /tmp/* /var/tmp/* /root/.cache /var/log/*.log /var/log/apt/* /var/cache/man/*
: > /etc/machine-id
rm -f /var/lib/dbus/machine-id /etc/ssh/ssh_host_* /var/lib/systemd/random-seed
echo "  done"
