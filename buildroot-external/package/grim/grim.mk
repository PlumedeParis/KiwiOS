################################################################################
#
# grim
#
################################################################################

# git tag
GRIM_VERSION = v1.4.1
GRIM_SITE = https://git.sr.ht/~emersion/grim
GRIM_SITE_METHOD = git
GRIM_LICENSE = MIT
GRIM_LICENSE_FILES = LICENSE
GRIM_DEPENDENCIES = libpng pixman wayland wayland-protocols host-wayland
GRIM_CONF_OPTS = -Dman-pages=disabled -Djpeg=disabled \
	-Dfish-completions=false -Dbash-completions=false

$(eval $(meson-package))
