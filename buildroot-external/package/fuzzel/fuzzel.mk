################################################################################
#
# fuzzel
#
################################################################################

FUZZEL_VERSION = 1.15.0
FUZZEL_SOURCE = $(FUZZEL_VERSION).tar.gz
FUZZEL_SITE = https://codeberg.org/dnkl/fuzzel/archive
FUZZEL_LICENSE = MIT
FUZZEL_LICENSE_FILES = LICENSE
FUZZEL_DEPENDENCIES = \
	fcft fontconfig pixman tllist libxkbcommon libpng \
	wayland wayland-protocols host-wayland

# SVG icons with the bundled nanosvg (no cairo/librsvg needed)
FUZZEL_CONF_OPTS = \
	-Denable-cairo=disabled \
	-Dpng-backend=libpng \
	-Dsvg-backend=nanosvg \
	-Dsystem-nanosvg=disabled

# Man pages need scdoc, which is not available as a host package.
define FUZZEL_DROP_MAN_PAGES
	$(SED) "/^subdir('doc')/d" $(@D)/meson.build
endef
FUZZEL_POST_PATCH_HOOKS += FUZZEL_DROP_MAN_PAGES

$(eval $(meson-package))
