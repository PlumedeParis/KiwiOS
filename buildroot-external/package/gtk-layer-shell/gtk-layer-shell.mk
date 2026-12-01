################################################################################
#
# gtk-layer-shell
#
################################################################################

# git tag
GTK_LAYER_SHELL_VERSION = v0.10.1
GTK_LAYER_SHELL_SITE = https://github.com/wmww/gtk-layer-shell.git
GTK_LAYER_SHELL_SITE_METHOD = git
GTK_LAYER_SHELL_LICENSE = LGPL-3.0+, MIT
GTK_LAYER_SHELL_LICENSE_FILES = LICENSE_LGPL.txt LICENSE_MIT.txt
GTK_LAYER_SHELL_INSTALL_STAGING = YES
GTK_LAYER_SHELL_DEPENDENCIES = libgtk3 wayland wayland-protocols host-wayland

GTK_LAYER_SHELL_CONF_OPTS = \
	-Dexamples=false \
	-Ddocs=false \
	-Dtests=false \
	-Dvapi=false

ifeq ($(BR2_PACKAGE_GOBJECT_INTROSPECTION),y)
GTK_LAYER_SHELL_CONF_OPTS += -Dintrospection=true
GTK_LAYER_SHELL_DEPENDENCIES += gobject-introspection
else
GTK_LAYER_SHELL_CONF_OPTS += -Dintrospection=false
endif

$(eval $(meson-package))
