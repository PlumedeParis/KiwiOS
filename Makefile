# Kiwi OS - top-level build entry point.
#
#   make iso        -> out/kiwios.iso  (full Buildroot build)
#   make qemu       -> boot out/kiwios.iso in QEMU (BIOS)
#   make qemu-uefi  -> boot out/kiwios.iso in QEMU (UEFI/OVMF)
#   make test       -> headless QEMU boot test (BIOS + UEFI, serial console)
#   make menuconfig / linux-menuconfig / savedefconfig
#   make br-<target> -> any Buildroot target, e.g. make br-labwc-rebuild
#   make theme      -> regenerate theme files from design/tokens.json
#   make artwork    -> regenerate logo, wallpapers, icons, sounds (rsvg-convert, ImageMagick, numpy, fonttools)
#   make clean / distclean

SHELL        := /bin/bash
TOP          := $(CURDIR)
BR_VERSION   := 2026.02.3
BR_DIR       := $(TOP)/buildroot
BUILD_DIR    := $(TOP)/build
OUT_DIR      := $(TOP)/out
EXTERNAL     := $(TOP)/buildroot-external
DEFCONFIG    := kiwios_defconfig

# Shared download cache (cached by CI); can be overridden from the environment.
export BR2_DL_DIR ?= $(TOP)/dl

BR_MAKE := $(MAKE) -C $(BR_DIR) O=$(BUILD_DIR) BR2_EXTERNAL=$(EXTERNAL)

.PHONY: all iso deps buildroot config menuconfig linux-menuconfig \
        busybox-menuconfig savedefconfig qemu qemu-uefi test clean \
        distclean help artwork theme

all: iso

help:
	@sed -n '2,10p' Makefile

deps:
	@$(TOP)/scripts/check-host-deps.sh

buildroot: $(BR_DIR)/.kiwi-$(BR_VERSION)

$(BR_DIR)/.kiwi-$(BR_VERSION):
	$(TOP)/scripts/fetch-buildroot.sh $(BR_VERSION) $(BR_DIR)
	touch $@

$(BUILD_DIR)/.config: $(EXTERNAL)/configs/$(DEFCONFIG) | buildroot
	$(BR_MAKE) $(DEFCONFIG)

config: buildroot $(BUILD_DIR)/.config

iso: deps config
	$(BR_MAKE)
	mkdir -p $(OUT_DIR)
	cp -f $(BUILD_DIR)/images/kiwios.iso $(OUT_DIR)/kiwios.iso
	cd $(OUT_DIR) && sha256sum kiwios.iso > kiwios.iso.sha256
	@echo
	@echo "==> $(OUT_DIR)/kiwios.iso ($$(du -h $(OUT_DIR)/kiwios.iso | cut -f1))"

menuconfig linux-menuconfig busybox-menuconfig: config
	$(BR_MAKE) $@

savedefconfig: config
	$(BR_MAKE) savedefconfig BR2_DEFCONFIG=$(EXTERNAL)/configs/$(DEFCONFIG)

br-%: config
	$(BR_MAKE) $*

theme:
	python3 $(TOP)/scripts/gen-theme.py

artwork: theme
	python3 $(TOP)/scripts/gen-artwork.py

qemu:
	$(TOP)/scripts/run-qemu.sh bios

qemu-uefi:
	$(TOP)/scripts/run-qemu.sh uefi

test:
	$(TOP)/scripts/qemu-boot-test.sh $(OUT_DIR)/kiwios.iso bios
	$(TOP)/scripts/qemu-boot-test.sh $(OUT_DIR)/kiwios.iso uefi
	$(TOP)/scripts/qemu-boot-test.sh $(OUT_DIR)/kiwios.iso bios 512

clean:
	rm -rf ./build ./out

distclean: clean
	rm -rf ./buildroot
