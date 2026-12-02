################################################################################
#
# gtk-session-lock
#
################################################################################

# git tag
GTK_SESSION_LOCK_VERSION = v0.2.0
GTK_SESSION_LOCK_SITE = https://github.com/Cu3PO42/gtk-session-lock.git
GTK_SESSION_LOCK_SITE_METHOD = git
GTK_SESSION_LOCK_LICENSE = GPL-3.0+, MIT
GTK_SESSION_LOCK_LICENSE_FILES = LICENSE_GPL.txt LICENSE_MIT.txt
GTK_SESSION_LOCK_INSTALL_STAGING = YES
GTK_SESSION_LOCK_DEPENDENCIES = libgtk3 wayland wayland-protocols host-wayland

GTK_SESSION_LOCK_CONF_OPTS = \
	-Dexamples=false \
	-Ddocs=false \
	-Dtests=false \
	-Dvapi=false

ifeq ($(BR2_PACKAGE_GOBJECT_INTROSPECTION),y)
GTK_SESSION_LOCK_CONF_OPTS += -Dintrospection=true
GTK_SESSION_LOCK_DEPENDENCIES += gobject-introspection
else
GTK_SESSION_LOCK_CONF_OPTS += -Dintrospection=false
endif

$(eval $(meson-package))
