# SPDX-License-Identifier: MIT
"""Kiwi OS installer engine: puts the system from the installation disc on a hard disk.

Disk layout (GPT, works with BIOS and UEFI firmware):
    1   1 MiB   BIOS boot partition (GRUB for BIOS)
    2 512 MiB   EFI system partition, FAT32, mounted at /boot/efi
    3  rest     Kiwi OS, ext4, mounted at /

Also usable from a terminal (root, installation disc):
    python3 /usr/lib/kiwi/kiwi_install.py --list
    python3 /usr/lib/kiwi/kiwi_install.py --disk /dev/sda --yes
"""
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import time

SQUASHFS = "/run/live/medium/live/filesystem.squashfs"
MEDIUM = "/run/live/medium"
TARGET = "/run/kiwi-install/target"
LOG = "/run/kiwi-install/install.log"
MIN_SIZE = 10 * 1024 ** 3          # 10 GB as VirtualBox counts it (GiB)
RECOMMENDED_SIZE = 25 * 1024 ** 3  # room for apps from Kiwi Store
LIVE_PACKAGES = ["live-boot", "live-boot-initramfs-tools", "live-tools"]

BIOS_BOOT = "21686148-6449-6E6F-744E-656564454649"
EFI_SYSTEM = "C12A7328-F81F-11D2-BA4B-00A0C93EC93B"
LINUX_ROOT_X86_64 = "4F68BCE3-E8CD-4DB1-96E7-FBCAF984B709"


def disk_size(n):
    """Disk size the way VirtualBox and Windows show it (1 GB = 1024³ bytes): "32 GB", "1.5 TB"."""
    gb = n / 1024 ** 3
    if gb >= 1024:
        return f"{gb / 1024:.1f} TB".replace(".0 ", " ")
    return f"{gb:.0f} GB" if gb >= 10 else f"{gb:.1f} GB".replace(".0 ", " ")


class InstallError(Exception):
    pass


# ---------------------------------------------------------------------------- disks
def _run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def _medium_disk():
    src = _run(["findmnt", "-n", "-o", "SOURCE", MEDIUM]).stdout.strip()
    if not src:
        return None
    parent = _run(["lsblk", "-n", "-o", "PKNAME", src]).stdout.strip()
    return "/dev/" + (parent or os.path.basename(src))


def list_disks():
    """Disks the system can be installed on: [{path, size, model, partitions, usable}]."""
    out = _run(["lsblk", "-J", "-b", "-o", "NAME,PATH,SIZE,MODEL,TYPE,RO,TRAN"]).stdout
    try:
        devices = json.loads(out).get("blockdevices", [])
    except ValueError:
        devices = []
    medium = _medium_disk()
    disks = []
    for d in devices:
        if d.get("type") != "disk" or d.get("ro") in (True, "1", 1):
            continue
        name = d.get("name", "")
        if name.startswith(("loop", "zram", "sr", "ram")) or d.get("path") == medium:
            continue
        size = int(d.get("size") or 0)
        model = (d.get("model") or "").strip() or name
        disks.append({"path": d["path"], "size": size, "model": model,
                      "partitions": len(d.get("children") or []),
                      "usable": size >= MIN_SIZE})
    return disks


def partition_path(disk, n):
    return f"{disk}p{n}" if re.search(r"\d$", disk) else f"{disk}{n}"


def efi_booted():
    return os.path.isdir("/sys/firmware/efi")


# ---------------------------------------------------------------------------- install
class Installer:
    """install(disk, progress) where progress(fraction 0..1, step_key) reports what happens."""

    def __init__(self, disk, progress=None, preseed=None, hostname="kiwi"):
        self.disk = disk
        self.progress = progress or (lambda f, s: None)
        self.preseed = preseed
        self.hostname = hostname
        self.mounts = []
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        self.log = open(LOG, "a")

    def sh(self, *cmd, chroot=False, input=None):
        if chroot:
            cmd = ("chroot", TARGET) + cmd
        self.log.write("$ " + " ".join(cmd) + "\n")
        self.log.flush()
        r = subprocess.run(cmd, input=input, stdout=self.log, stderr=subprocess.STDOUT, text=True,
                           env=dict(os.environ, DEBIAN_FRONTEND="noninteractive", LANG="C.UTF-8"))
        if r.returncode != 0:
            raise InstallError(f"{' '.join(cmd)} failed ({r.returncode}). See {LOG}.")

    def mount(self, *args):
        self.sh("mount", *args)
        self.mounts.append(args[-1])

    def cleanup(self):
        subprocess.run(["sync"])
        for m in reversed(self.mounts):
            if subprocess.run(["umount", "-R", m], capture_output=True).returncode != 0:
                subprocess.run(["umount", "-l", m], capture_output=True)
        self.mounts = []

    def run(self):
        try:
            self.log.write(f"\n=== Kiwi OS installation {datetime.datetime.now()} on {self.disk}\n")
            if not os.path.exists(SQUASHFS):
                raise InstallError("The installation disc was not found.")
            self.partition()
            self.copy()
            self.configure()
            self.bootloader()
            self.progress(1.0, "done")
        finally:
            self.cleanup()
            subprocess.run(["sync"])
            self.log.close()

    # 0 - 6 %
    def partition(self):
        self.progress(0.01, "partition")
        disk = self.disk
        for part in _run(["lsblk", "-ln", "-o", "PATH", disk]).stdout.split()[1:]:
            subprocess.run(["umount", "-l", part], capture_output=True)
            subprocess.run(["swapoff", part], capture_output=True)
        self.sh("wipefs", "--all", "--force", disk)
        layout = (f"label: gpt\n"
                  f"size=1MiB, type={BIOS_BOOT}, name=\"BIOS boot\"\n"
                  f"size=512MiB, type={EFI_SYSTEM}, name=\"EFI system\"\n"
                  f"type={LINUX_ROOT_X86_64}, name=\"Kiwi OS\"\n")
        self.sh("sfdisk", "--wipe", "always", "--wipe-partitions", "always", disk, input=layout)
        self.sh("partprobe", disk) if shutil.which("partprobe") else None
        self.sh("udevadm", "settle", "--timeout=30")
        self.efi = partition_path(disk, 2)
        self.root = partition_path(disk, 3)
        for _ in range(50):
            if os.path.exists(self.efi) and os.path.exists(self.root):
                break
            time.sleep(0.2)
        self.progress(0.03, "format")
        self.sh("mkfs.vfat", "-F", "32", "-n", "KIWI-EFI", self.efi)
        self.sh("mkfs.ext4", "-q", "-F", "-L", "KiwiOS", self.root)
        os.makedirs(TARGET, exist_ok=True)
        self.mount(self.root, TARGET)
        os.makedirs(os.path.join(TARGET, "boot/efi"), exist_ok=True)
        self.mount("-o", "umask=0077", self.efi, os.path.join(TARGET, "boot/efi"))
        self.progress(0.06, "copy")

    # 6 - 85 %
    def copy(self):
        cmd = ["unsquashfs", "-f", "-percentage", "-d", TARGET, SQUASHFS]
        self.log.write("$ " + " ".join(cmd) + "\n")
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=self.log, text=True, bufsize=1)
        for line in proc.stdout:
            m = re.match(r"\s*(\d+)\s*$", line)
            if m:
                self.progress(0.06 + 0.79 * min(int(m.group(1)), 100) / 100, "copy")
        if proc.wait() != 0:
            raise InstallError(f"Copying the system failed. See {LOG}.")

    # 85 - 93 %
    def configure(self):
        self.progress(0.86, "configure")
        for d in ("dev", "dev/pts", "proc", "sys", "run"):
            os.makedirs(os.path.join(TARGET, d), exist_ok=True)
        self.mount("--rbind", "/dev", os.path.join(TARGET, "dev"))
        self.mount("-t", "proc", "proc", os.path.join(TARGET, "proc"))
        self.mount("--rbind", "/sys", os.path.join(TARGET, "sys"))
        self.mount("-t", "tmpfs", "tmpfs", os.path.join(TARGET, "run"))

        def uuid(dev):
            return _run(["blkid", "-s", "UUID", "-o", "value", dev]).stdout.strip()
        with open(os.path.join(TARGET, "etc/fstab"), "w") as f:
            f.write("# <file system>  <mount point>  <type>  <options>  <dump>  <pass>\n"
                    f"UUID={uuid(self.root)}  /          ext4  noatime,errors=remount-ro  0  1\n"
                    f"UUID={uuid(self.efi)}  /boot/efi  vfat  umask=0077         0  1\n")
        with open(os.path.join(TARGET, "etc/hostname"), "w") as f:
            f.write(self.hostname + "\n")
        version = open("/etc/kiwi/version").read().strip()
        with open(os.path.join(TARGET, "etc/kiwi/installed"), "w") as f:
            f.write(f"Kiwi OS {version} installed on {datetime.date.today().isoformat()}\n")
        if self.preseed:
            path = os.path.join(TARGET, "etc/kiwi/oobe-preseed.json")
            with open(path, "w") as f:
                json.dump(self.preseed, f)
            os.chmod(path, 0o644)
        # the installed system does not need the live-boot scripts
        installed = [p for p in LIVE_PACKAGES
                     if _run(["chroot", TARGET, "dpkg-query", "-W", "-f=${Status}", p]).stdout.endswith(" installed")]
        if installed:
            self.sh("apt-get", "purge", "-y", "-q", *installed, chroot=True)
        self.progress(0.90, "configure")
        self.sh("update-initramfs", "-u", "-k", "all", chroot=True)

    # 93 - 100 %
    def bootloader(self):
        self.progress(0.93, "bootloader")
        theme_src = os.path.join(MEDIUM, "boot/grub/themes/kiwi")
        theme_dst = os.path.join(TARGET, "boot/grub/themes/kiwi")
        if os.path.isdir(theme_src):
            shutil.copytree(theme_src, theme_dst, dirs_exist_ok=True)
        self.sh("grub-install", "--target=i386-pc", "--recheck", self.disk, chroot=True)
        # the "removable" path (EFI/BOOT/BOOTX64.EFI) starts on any UEFI firmware,
        # including VirtualBox, which forgets its boot entries
        self.sh("grub-install", "--target=x86_64-efi", "--efi-directory=/boot/efi",
                "--bootloader-id=kiwios", "--removable", "--no-nvram", chroot=True)
        if efi_booted():
            subprocess.run(["chroot", TARGET, "grub-install", "--target=x86_64-efi", "--efi-directory=/boot/efi",
                            "--bootloader-id=kiwios"], stdout=self.log, stderr=subprocess.STDOUT)
        self.progress(0.97, "bootloader")
        self.sh("update-grub", chroot=True)


def power(action):
    """Restart or shut down from the installation disc.

    A normal shutdown hangs while the live system tries to unmount the disc it
    runs from. Nothing on the live system needs saving and the new disk is
    already unmounted, so flush the disks and restart at once."""
    subprocess.run(["sync"])
    subprocess.Popen(["systemctl", action, "--force", "--force"])


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description="Install Kiwi OS on a hard disk (erases the disk).")
    ap.add_argument("--list", action="store_true", help="list the disks")
    ap.add_argument("--disk", help="disk to erase and install on, e.g. /dev/sda")
    ap.add_argument("--yes", action="store_true", help="do not ask for confirmation")
    ap.add_argument("--preseed", help="first-start account for tests: user:password")
    args = ap.parse_args(argv)
    if args.list or not args.disk:
        for d in list_disks():
            print(f"{d['path']:12} {disk_size(d['size']):>8}  {d['model']}"
                  + ("" if d["usable"] else "  (too small)"))
        return 0
    if not args.yes:
        if input(f"Erase {args.disk} and install Kiwi OS? Type yes: ").strip() != "yes":
            return 1
    preseed = None
    if args.preseed:
        user, _, password = args.preseed.partition(":")
        preseed = {"fullname": user.capitalize(), "username": user, "password": password,
                   "hostname": "kiwi-test", "timezone": "Etc/UTC", "lang": "en_US.UTF-8",
                   "layout": "us", "variant": "", "auto_updates": False}

    def show(fraction, step):
        print(f"{fraction * 100:5.1f} %  {step}", flush=True)
    Installer(args.disk, show, preseed).run()
    print("Kiwi OS is installed.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
