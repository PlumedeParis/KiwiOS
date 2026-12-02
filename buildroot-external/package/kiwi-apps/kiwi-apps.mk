################################################################################
#
# kiwi-apps
#
################################################################################

KIWI_APPS_VERSION = 1.0
KIWI_APPS_SITE = $(BR2_EXTERNAL_KIWIOS_PATH)/package/kiwi-apps/src
KIWI_APPS_SITE_METHOD = local
KIWI_APPS_LICENSE = MIT
KIWI_APPS_DEPENDENCIES = python3 python-gobject python-pycairo libgtk3 gtk-session-lock kiwi-auth grim gtk-layer-shell

define KIWI_APPS_INSTALL_TARGET_CMDS
	mkdir -p $(TARGET_DIR)/usr/lib/kiwi $(TARGET_DIR)/usr/bin \
		$(TARGET_DIR)/usr/share/applications
	$(INSTALL) -m 0644 $(@D)/lib/*.py $(TARGET_DIR)/usr/lib/kiwi/
	$(INSTALL) -m 0755 $(@D)/bin/* $(TARGET_DIR)/usr/bin/
	$(INSTALL) -m 0644 $(@D)/applications/*.desktop $(TARGET_DIR)/usr/share/applications/
	# PNG sizes only: there is no SVG pixbuf loader on Kiwi OS, and GTK
	# would otherwise pick the scalable SVG for unusual sizes.
	for d in $(@D)/icons/*x*; do \
		$(INSTALL) -d $(TARGET_DIR)/usr/share/icons/hicolor/$$(basename $$d)/apps && \
		$(INSTALL) -m 0644 $$d/* $(TARGET_DIR)/usr/share/icons/hicolor/$$(basename $$d)/apps/ || exit 1; \
	done
endef

$(eval $(generic-package))
