################################################################################
#
# vbox-guest-utils
#
################################################################################

VBOX_GUEST_UTILS_VERSION = 7.2.22
VBOX_GUEST_UTILS_SOURCE = VBoxGuestAdditions_$(VBOX_GUEST_UTILS_VERSION).iso
VBOX_GUEST_UTILS_SITE = https://download.virtualbox.org/virtualbox/$(VBOX_GUEST_UTILS_VERSION)
VBOX_GUEST_UTILS_LICENSE = GPL-2.0 (Linux Guest Additions)
VBOX_GUEST_UTILS_EXTRACT_DEPENDENCIES = host-xorriso
VBOX_GUEST_UTILS_DEPENDENCIES = zlib

# The ISO contains a makeself archive which contains a tarball.
define VBOX_GUEST_UTILS_EXTRACT_CMDS
	$(HOST_DIR)/bin/xorriso -osirrox on \
		-indev $(VBOX_GUEST_UTILS_DL_DIR)/$(VBOX_GUEST_UTILS_SOURCE) \
		-extract /VBoxLinuxAdditions.run $(@D)/VBoxLinuxAdditions.run
	chmod u+w $(@D)/VBoxLinuxAdditions.run
	sh $(@D)/VBoxLinuxAdditions.run --noexec --nox11 --target $(@D)/run
	mkdir -p $(@D)/ga
	tar -xjf $(@D)/run/VBoxGuestAdditions-amd64.tar.bz2 -C $(@D)/ga
	rm -rf $(@D)/run $(@D)/VBoxLinuxAdditions.run
endef

define VBOX_GUEST_UTILS_INSTALL_TARGET_CMDS
	$(INSTALL) -D -m 0755 $(@D)/ga/sbin/VBoxService $(TARGET_DIR)/usr/sbin/VBoxService
	$(INSTALL) -D -m 0755 $(@D)/ga/bin/VBoxDRMClient $(TARGET_DIR)/usr/bin/VBoxDRMClient
	$(INSTALL) -D -m 0755 $(@D)/ga/bin/VBoxClient $(TARGET_DIR)/usr/bin/VBoxClient
	$(INSTALL) -D -m 0755 $(@D)/ga/bin/VBoxControl $(TARGET_DIR)/usr/bin/VBoxControl
	$(INSTALL) -D -m 0755 $(@D)/ga/other/mount.vboxsf $(TARGET_DIR)/sbin/mount.vboxsf
endef

define VBOX_GUEST_UTILS_INSTALL_INIT_SYSV
	$(INSTALL) -D -m 0755 $(VBOX_GUEST_UTILS_PKGDIR)/S35vboxguest \
		$(TARGET_DIR)/etc/init.d/S35vboxguest
endef

define VBOX_GUEST_UTILS_USERS
	- - vboxsf -1 - - - - VirtualBox shared folders
endef

$(eval $(generic-package))
