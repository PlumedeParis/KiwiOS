################################################################################
#
# labwc
#
################################################################################

LABWC_VERSION = 0.9.8
LABWC_SITE = https://github.com/labwc/labwc.git
LABWC_SITE_METHOD = git
LABWC_LICENSE = GPL-2.0
LABWC_LICENSE_FILES = LICENSE
LABWC_DEPENDENCIES = \
	wlroots wayland wayland-protocols libxkbcommon libdrm libxml2 \
	libglib2 cairo pango libinput pixman libpng libsfdo \
	host-pkgconf host-wayland

LABWC_CONF_OPTS = \
	-Dman-pages=disabled \
	-Dxwayland=disabled \
	-Dicon=enabled \
	-Dtest=disabled

ifeq ($(BR2_PACKAGE_LIBRSVG),y)
LABWC_CONF_OPTS += -Dsvg=enabled
LABWC_DEPENDENCIES += librsvg
else
LABWC_CONF_OPTS += -Dsvg=disabled
endif

ifeq ($(BR2_SYSTEM_ENABLE_NLS),y)
LABWC_CONF_OPTS += -Dnls=enabled
LABWC_DEPENDENCIES += $(TARGET_NLS_DEPENDENCIES)
else
LABWC_CONF_OPTS += -Dnls=disabled
endif

$(eval $(meson-package))
