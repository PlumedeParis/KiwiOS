include $(sort $(wildcard $(BR2_EXTERNAL_KIWIOS_PATH)/package/*/*.mk))

# Kiwi OS boot splash: colours from design/tokens.json (psplash-colors.mk)
# and a thin progress line (bar frame image in the background colour).
include $(BR2_EXTERNAL_KIWIOS_PATH)/board/kiwios/psplash-colors.mk
define KIWIOS_PSPLASH_THEME
	$(SED) 's/^#define PSPLASH_BACKGROUND_COLOR .*/#define PSPLASH_BACKGROUND_COLOR $(KIWIOS_PSPLASH_BG)/' \
		-e 's/^#define PSPLASH_TEXT_COLOR .*/#define PSPLASH_TEXT_COLOR $(KIWIOS_PSPLASH_TEXT)/' \
		-e 's/^#define PSPLASH_BAR_COLOR .*/#define PSPLASH_BAR_COLOR $(KIWIOS_PSPLASH_BAR)/' \
		-e 's/^#define PSPLASH_BAR_BACKGROUND_COLOR .*/#define PSPLASH_BAR_BACKGROUND_COLOR $(KIWIOS_PSPLASH_BAR_BG)/' \
		$(@D)/psplash-colors.h
	cp $(BR2_EXTERNAL_KIWIOS_PATH)/board/kiwios/splash-bar.png $(@D)/base-images/psplash-bar.png
endef
PSPLASH_POST_PATCH_HOOKS += KIWIOS_PSPLASH_THEME

# NetSurf's GTK resources embed an XPM icon (glib-compile-resources
# to-pixdata), so the *host* gdk-pixbuf needs its XPM ("others") loaders.
HOST_GDK_PIXBUF_CONF_OPTS += -Dothers=enabled

# Waybar needs libxkbcommon's xkbregistry, which Buildroot disables by
# default; it requires libxml2, so make sure libxml2 is built first.
LIBXKBCOMMON_CONF_OPTS := $(filter-out -Denable-xkbregistry=false,$(LIBXKBCOMMON_CONF_OPTS)) -Denable-xkbregistry=true
$(LIBXKBCOMMON_TARGET_CONFIGURE): | libxml2

# The Kiwi apps draw with cairo (wallpaper backdrop, graphs, avatar), which
# needs PyGObject's cairo integration. Buildroot disables it; enable it and
# build pycairo first. PyGObject finds pycairo through pkg-config, so put
# py3cairo.h and a py3cairo.pc into staging after pycairo is installed.
PYTHON_GOBJECT_CONF_OPTS := $(filter-out -Dpycairo=disabled,$(PYTHON_GOBJECT_CONF_OPTS)) -Dpycairo=enabled
$(PYTHON_GOBJECT_TARGET_CONFIGURE): | python-pycairo

define KIWIOS_PYCAIRO_STAGING
	$(INSTALL) -D -m 0644 \
		$(TARGET_DIR)/usr/lib/python$(PYTHON3_VERSION_MAJOR)/site-packages/cairo/include/py3cairo.h \
		$(STAGING_DIR)/usr/include/pycairo/py3cairo.h
	$(INSTALL) -D -m 0644 $(BR2_EXTERNAL_KIWIOS_PATH)/board/kiwios/py3cairo.pc.in \
		$(STAGING_DIR)/usr/lib/pkgconfig/py3cairo.pc
	$(SED) 's/@VERSION@/$(PYTHON_PYCAIRO_VERSION)/' $(STAGING_DIR)/usr/lib/pkgconfig/py3cairo.pc
endef
PYTHON_PYCAIRO_POST_INSTALL_TARGET_HOOKS += KIWIOS_PYCAIRO_STAGING
