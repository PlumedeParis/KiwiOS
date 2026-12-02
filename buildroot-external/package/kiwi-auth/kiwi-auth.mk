################################################################################
#
# kiwi-auth
#
################################################################################

KIWI_AUTH_VERSION = 1.0
KIWI_AUTH_SITE = $(BR2_EXTERNAL_KIWIOS_PATH)/package/kiwi-auth/src
KIWI_AUTH_SITE_METHOD = local
KIWI_AUTH_LICENSE = MIT
KIWI_AUTH_DEPENDENCIES = libxcrypt

define KIWI_AUTH_BUILD_CMDS
	$(TARGET_CC) $(TARGET_CFLAGS) -Wall -Wextra -O2 -D_GNU_SOURCE \
		-o $(@D)/kiwi-checkpass $(@D)/kiwi-checkpass.c $(TARGET_LDFLAGS) -lcrypt
endef

define KIWI_AUTH_INSTALL_TARGET_CMDS
	$(INSTALL) -D -m 4755 $(@D)/kiwi-checkpass $(TARGET_DIR)/usr/libexec/kiwi/kiwi-checkpass
endef

define KIWI_AUTH_PERMISSIONS
	/usr/libexec/kiwi/kiwi-checkpass f 4755 0 0 - - - - -
endef

$(eval $(generic-package))
