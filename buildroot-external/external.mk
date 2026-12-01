include $(sort $(wildcard $(BR2_EXTERNAL_KIWIOS_PATH)/package/*/*.mk))

# Kiwi OS boot splash colours (dark gray background, kiwi-green bar).
define KIWIOS_PSPLASH_COLORS
	$(SED) 's/^#define PSPLASH_BACKGROUND_COLOR .*/#define PSPLASH_BACKGROUND_COLOR 0x1b,0x1d,0x1e/' \
		-e 's/^#define PSPLASH_TEXT_COLOR .*/#define PSPLASH_TEXT_COLOR 0x8a,0x90,0x96/' \
		-e 's/^#define PSPLASH_BAR_COLOR .*/#define PSPLASH_BAR_COLOR 0x8e,0xe0,0x00/' \
		-e 's/^#define PSPLASH_BAR_BACKGROUND_COLOR .*/#define PSPLASH_BAR_BACKGROUND_COLOR 0x2b,0x2e,0x30/' \
		$(@D)/psplash-colors.h
endef
PSPLASH_POST_PATCH_HOOKS += KIWIOS_PSPLASH_COLORS

# NetSurf's GTK resources embed an XPM icon (glib-compile-resources
# to-pixdata), so the *host* gdk-pixbuf needs its XPM ("others") loaders.
HOST_GDK_PIXBUF_CONF_OPTS += -Dothers=enabled

# Waybar needs libxkbcommon's xkbregistry, which Buildroot disables by
# default; it requires libxml2, so make sure libxml2 is built first.
LIBXKBCOMMON_CONF_OPTS := $(filter-out -Denable-xkbregistry=false,$(LIBXKBCOMMON_CONF_OPTS)) -Denable-xkbregistry=true
$(LIBXKBCOMMON_TARGET_CONFIGURE): | libxml2
