################################################################################
#
# waybar
#
################################################################################

WAYBAR_VERSION = 0.14.0
WAYBAR_SITE = https://github.com/Alexays/Waybar.git
WAYBAR_SITE_METHOD = git
WAYBAR_LICENSE = MIT
WAYBAR_LICENSE_FILES = LICENSE
WAYBAR_DEPENDENCIES = \
	gtkmm3 gtk-layer-shell jsoncpp spdlog fmt libsigc libxkbcommon \
	wayland wayland-protocols host-wayland

# Keep the bar small: only the modules Kiwi OS uses.
WAYBAR_CONF_OPTS = \
	-Dlibcxx=false \
	-Dlibnl=disabled \
	-Dlibudev=disabled \
	-Dlibevdev=disabled \
	-Dpulseaudio=disabled \
	-Dupower_glib=disabled \
	-Dpipewire=disabled \
	-Dmpris=disabled \
	-Dsystemd=disabled \
	-Ddbusmenu-gtk=disabled \
	-Dman-pages=disabled \
	-Dmpd=disabled \
	-Drfkill=disabled \
	-Dsndio=disabled \
	-Dlogind=disabled \
	-Dtests=disabled \
	-Djack=disabled \
	-Dwireplumber=disabled \
	-Dcava=disabled \
	-Dgps=disabled \
	-Dexperimental=false \
	-Dniri=false \
	-Dlogin-proxy=false

ifeq ($(BR2_PACKAGE_LIBINPUT),y)
WAYBAR_CONF_OPTS += -Dlibinput=enabled
WAYBAR_DEPENDENCIES += libinput
else
WAYBAR_CONF_OPTS += -Dlibinput=disabled
endif

$(eval $(meson-package))
