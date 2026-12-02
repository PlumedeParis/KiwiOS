################################################################################
#
# kiwi-fonts
#
################################################################################

KIWI_FONTS_VERSION = 4.1
KIWI_FONTS_SOURCE = Inter-$(KIWI_FONTS_VERSION).zip
KIWI_FONTS_SITE = https://github.com/rsms/inter/releases/download/v$(KIWI_FONTS_VERSION)
KIWI_FONTS_JBM_VERSION = 2.304
KIWI_FONTS_EXTRA_DOWNLOADS = \
	https://github.com/JetBrains/JetBrainsMono/releases/download/v$(KIWI_FONTS_JBM_VERSION)/JetBrainsMono-$(KIWI_FONTS_JBM_VERSION).zip
KIWI_FONTS_LICENSE = OFL-1.1
KIWI_FONTS_LICENSE_FILES = inter/LICENSE.txt jbm/OFL.txt

define KIWI_FONTS_EXTRACT_CMDS
	mkdir -p $(@D)/inter $(@D)/jbm
	unzip -q -o $(KIWI_FONTS_DL_DIR)/$(KIWI_FONTS_SOURCE) -d $(@D)/inter
	unzip -q -o $(KIWI_FONTS_DL_DIR)/JetBrainsMono-$(KIWI_FONTS_JBM_VERSION).zip -d $(@D)/jbm
endef

KIWI_FONTS_INTER_STYLES = Regular Medium SemiBold Bold Italic
KIWI_FONTS_JBM_STYLES = Regular Bold Italic

define KIWI_FONTS_INSTALL_TARGET_CMDS
	$(foreach s,$(KIWI_FONTS_INTER_STYLES),\
		$(INSTALL) -D -m 0644 $(@D)/inter/extras/ttf/Inter-$(s).ttf \
			$(TARGET_DIR)/usr/share/fonts/inter/Inter-$(s).ttf$(sep))
	$(foreach s,$(KIWI_FONTS_JBM_STYLES),\
		$(INSTALL) -D -m 0644 $(@D)/jbm/fonts/ttf/JetBrainsMono-$(s).ttf \
			$(TARGET_DIR)/usr/share/fonts/jetbrains-mono/JetBrainsMono-$(s).ttf$(sep))
	$(INSTALL) -D -m 0644 $(@D)/inter/LICENSE.txt $(TARGET_DIR)/usr/share/fonts/inter/LICENSE.txt
	$(INSTALL) -D -m 0644 $(@D)/jbm/OFL.txt $(TARGET_DIR)/usr/share/fonts/jetbrains-mono/OFL.txt
endef

$(eval $(generic-package))
