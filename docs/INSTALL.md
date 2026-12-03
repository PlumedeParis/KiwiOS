# Install Kiwi OS 2 in VirtualBox

Kiwi OS 2 installs on a virtual hard disk, like Windows in a virtual machine:
you install it once, then it starts from its own disk, keeps your files, your
apps and your settings, and asks for your password.

It only ever touches the **virtual** disk of the virtual machine. Your real
computer, Windows and your files are not changed.

## What you need

- [VirtualBox](https://www.virtualbox.org) 7.0 or later
- `kiwios-2.0.0-x86_64.iso` (about 740 MB)
- 4 GB of free memory and about 30 GB of free disk space on your computer

## 1. Create the virtual machine

In VirtualBox, click **New**:

| | |
|---|---|
| Name | `Kiwi OS` |
| ISO Image | choose `kiwios-2.0.0-x86_64.iso` |
| Type / Version | **Linux** / **Debian (64-bit)** |
| Skip Unattended Installation | **ticked** (Kiwi OS has its own installer) |
| Base Memory | **4096 MB** (2048 MB minimum) |
| Processors | **2** or more |
| Enable EFI | optional (both work) |
| Hard Disk | **Create a virtual hard disk now**, size **32 GB** or more (10 GB minimum; 25 GB or more to install apps) |

The virtual disk grows only as it fills up: a 32 GB disk with Kiwi OS
installed uses about 3 GB on your computer.

Then open **Settings** for the new machine:

- **Display**: Graphics Controller **VMSVGA**, Video Memory 128 MB.
  *Enable 3D Acceleration* is optional (some games and 3D apps need it).
- **Network**: Adapter 1, Attached to **NAT** (the default).
- Optional: **General → Advanced → Shared Clipboard: Bidirectional**.

## 2. Install

1. Click **Start**. The Kiwi OS menu appears; press **Enter** (or wait).
2. **Install Kiwi OS**: choose your language, then **Next**.
3. Choose the disk (the virtual hard disk you created), then **Next**.
4. Check and click **Install**. It takes about five minutes.
5. The computer restarts by itself. You do not need to remove the disc: when
   Kiwi OS is installed, the disc's menu starts it from the hard disk.

## 3. First start

Like a new Windows PC, Kiwi OS asks a few questions the first time:

1. **Language**: English or Français
2. **Keyboard layout**: try it in the box below the list
3. **Time zone**: search for your city
4. **Your account**: your name, a user name, a password, and the computer's
   name. This account is an administrator: it can install apps.
5. **Updates**: security updates are installed automatically (recommended)

Click **Finish**: your desktop opens. Next time, the login screen asks for
your password.

## Everyday use

- **Start menu**: the **K** button (or the Windows key). Lock, Log out,
  Restart and Shut down are at the bottom.
- **Firefox**: searches with DuckDuckGo, blocks ads and trackers, and has
  Private windows. Log in to your accounts as usual.
- **Kiwi Store** (shopping bag icon): click **Install** to add an app,
  **Open** to start it, and the bin icon to remove it. Apps come from Debian
  and Flathub. **Updates** installs updates for Kiwi OS and your apps.
- **Files**: your Documents, Downloads, Pictures, Music and Videos folders
  are kept on the virtual disk.
- **Lock** the screen with Windows+L.
- **Settings**: style (Dark, Light, High contrast), accent colour, wallpaper,
  keyboard, language, network, sound and display.

To remove Kiwi OS, delete the virtual machine in VirtualBox (*Remove → Delete
all files*).

## Troubleshooting

| Problem | What to do |
|---|---|
| "No bootable medium" | Settings → Storage: put the ISO in the optical drive |
| Black screen after the menu | Advanced options → *Install Kiwi OS with safe graphics*; check the controller is VMSVGA |
| "Too small" next to the disk | The virtual disk must be at least 10 GB: create a larger one in Settings → Storage |
| No disk in the list | Add a virtual hard disk in Settings → Storage (controller SATA), then restart |
| The screen does not follow the window size | View → *Auto-resize Guest Display* must be on |
| A game or 3D app is very slow or does not open | Settings → Display → *Enable 3D Acceleration* |
| Forgot the password | There is no recovery: delete the VM and install again |

To see what happens during start-up: Advanced options → *Show boot messages
(troubleshooting)*.
