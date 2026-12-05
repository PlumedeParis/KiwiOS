# Install Kiwi OS 2 in VirtualBox

Kiwi OS 2 installs on a virtual hard disk, like Windows in a virtual machine:
you install it once, then it starts from its own disk, keeps your files, your
apps and your settings, and asks for your password.

It only ever touches the **virtual** disk of the virtual machine. Your real
computer, Windows and your files are not changed.

## What you need

- [VirtualBox](https://www.virtualbox.org) 7.0 or later
- `kiwios-2.3.0-x86_64.iso` (about 500 MB)
- 4 GB of free memory and about 30 GB of free disk space on your computer

## 1. Create the virtual machine

In VirtualBox, click **New**:

| | |
|---|---|
| Name | `Kiwi OS` |
| ISO Image | choose `kiwios-2.3.0-x86_64.iso` |
| Type / Version | **Linux** / **Debian (64-bit)** |
| Skip Unattended Installation | **ticked** (Kiwi OS has its own installer) |
| Base Memory | **4096 MB** (2048 MB minimum) |
| Processors | **2** or more |
| Enable EFI | optional (both work) |
| Hard Disk | **Create a virtual hard disk now**, size **32 GB** or more (10 GB minimum; 25 GB or more to install apps) |

The virtual disk grows only as it fills up: a 32 GB disk with Kiwi OS
installed uses about 3 GB on your computer.

Then open **Settings** for the new machine:

- **Display**: Graphics Controller **VMSVGA**, Video Memory **128 MB**, and
  tick **Enable 3D Acceleration** if your computer allows it (smoother
  desktop, needed by some games). Kiwi OS finds out by itself whether 3D works.
- **Network**: Adapter 1, Attached to **NAT** (the default). In **Advanced**,
  Adapter Type **Paravirtualized Network (virtio-net)** is the fastest.
- **USB**: untick *Enable USB Controller* unless you plug in USB devices.
- Optional: **General → Advanced → Shared Clipboard: Bidirectional**.

See [Best performance](#best-performance) below for every setting, with the
French names VirtualBox uses.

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

- **Top bar**: the **K** at the top left opens the Kiwi menu (About This Kiwi,
  System Settings, Kiwi Store, Activity Monitor, Restart, Shut Down, Lock
  Screen, Log Out). Next to it, the name of the app you are using. On the
  right: keyboard layout, network, volume, **Control Center** (the switch
  icon) and the date and time.
- **Dock** at the bottom: click an app to open it, click again to hide or
  show its window. A dot shows which apps are open. Right-click an app for
  its windows, *Keep in Dock* and *Quit*. Files you delete go to the
  **Trash** at the end of the Dock: click it to open it, right-click it to
  empty it. Change its size, position and
  magnification in **Settings → Desktop & Dock**.
- **Launchpad** (the grid icon in the Dock, or the Windows key): every app,
  with a search box. Just type to search, Enter opens the first result.
- **Control Center** (switch icon, or Windows+A): network, Do Not Disturb,
  Dark/Light, screenshot, volume, lock, appearance and settings.
- **Windows** have three coloured buttons at the top left: red closes, yellow
  minimises (bring it back from the Dock), green makes the window full
  screen (or press F11; press F11 again to come back). In full screen, touch
  the bottom of the screen to show the Dock. Double-click the title bar to
  make a window as big as possible without full screen.
- **Firefox**: searches with DuckDuckGo, blocks ads and trackers, and has
  Private windows. Log in to your accounts as usual.
- **Kiwi Store** (shopping bag icon): click **Install** to add an app,
  **Open** to start it, and the bin icon to remove it. Apps come from Debian
  and Flathub. **Updates** installs updates for Kiwi OS and your apps. The
  Store checks there is enough free space first.
- **Files**: your Documents, Downloads, Pictures, Music and Videos folders
  are kept on the virtual disk. Deleting moves files to the Trash (restore
  them from there); Shift+Delete deletes for good.
- **Desktop**: what is in your Desktop folder shows up on the desktop, with
  the **Trash** at the top right. Double-click to open, drag to move, drop
  files on a folder or the Trash. Right-click the desktop for New Folder,
  New Text Document, **Add Widget** (Clock, Calendar, Notes, System Monitor)
  and Clean Up. To put an app on the desktop: right-click it in Launchpad >
  *Add to Desktop*. Turn icons or widgets off in **Settings → Desktop & Dock**.
- **Trash**: deleted files stay in the Trash until you empty it (right-click
  the Trash > *Empty Trash*); then they are deleted for good.
- **Kiwi Tour**: starts at the first login; open it again from Launchpad or
  the desktop's right-click menu.
- **Windows programs**: double-click an `.exe` or `.msi` file (for example in
  Downloads). The first time, Kiwi OS offers to install *Windows App Support*
  (Wine, about 130 MB to download, more if Flathub's shared runtime is not
  there yet; only an administrator can install it). Programs you install
  appear in Launchpad. The **Windows Programs** app (in Launchpad) opens a
  program, uninstalls one, adds .NET support (for programs that need it) or
  opens Wine settings. Many apps and older games work, but not all: programs
  with anti-cheat or that need special drivers do not.
- **Lock** the screen with Windows+L.
- **Settings**: style (Dark, Light, High contrast), accent colour, wallpaper,
  Desktop & Dock, Notifications, keyboard, language, network, sound and
  display.

Keyboard shortcuts: Windows key or Windows+Space = Launchpad, Windows+A =
Control Center, Windows+L = lock, Alt+Tab = switch windows, Print Screen =
screenshot.

## Best performance

Kiwi OS 2 is made to stay light, but a virtual machine is only as fast as the
resources you give it. Shut down Kiwi OS before changing these settings.
French names (VirtualBox in French) are in brackets.

| Setting | Best value | Why |
|---|---|---|
| System → Motherboard → Base Memory (*Système → Carte mère → Mémoire vive*) | **4096 MB** (2048 MB minimum) | Firefox and the Store apps need room; less memory means swapping and freezes |
| System → Processor → Processors (*Système → Processeur → Nombre de processeurs*) | **2**, or 4 if your PC has 8 or more | More is not better: leave at least half of your real processors to Windows |
| System → Acceleration → Paravirtualization (*Accélération → Interface de paravirtualisation*) | **Default** or **KVM** | Faster timers and less CPU use |
| Display → Screen → Video Memory (*Affichage → Écran → Mémoire vidéo*) | **128 MB** | Enough for full HD and 4K screens |
| Display → Graphics Controller (*Contrôleur graphique*) | **VMSVGA** | The only one with automatic resize in Linux |
| Display → Enable 3D Acceleration (*Activer l'accélération 3D*) | **ticked** if it works on your PC | Kiwi OS then draws the desktop with the GPU; if 3D does not really work, it falls back to software drawing by itself |
| Network → Adapter 1 → Advanced → Adapter Type (*Réseau → Carte 1 → Avancé → Type de carte*) | **Paravirtualized Network (virtio-net)** (*Réseau paravirtualisé (virtio-net)*) | Fastest network, least CPU |
| USB → Enable USB Controller (*USB → Activer le contrôleur USB*) | **unticked** unless you need USB devices | One less device to emulate |
| Storage → Controller: SATA → Use Host I/O Cache (*Stockage → Utiliser le cache E/S de l'hôte*) | **ticked** | Faster disk on most PCs |
| Audio (*Son*) | untick *Enable Audio* (*Activer le son*) if you do not need sound | Saves a little CPU |

On your real computer:

- Keep **at least 25 GB free** on the drive that holds the virtual disk.
- In Windows, turn off **Memory integrity** (*Intégrité de la mémoire*:
  Windows Security → Device security → Core isolation) if VirtualBox shows a
  green turtle at the bottom of its window: the turtle means VirtualBox runs
  slowly without hardware virtualisation.
- Make sure virtualisation (Intel VT-x / AMD-V, *SVM*) is turned on in your
  PC's BIOS.
- Close heavy programs (games, other virtual machines) while Kiwi OS runs.

Inside Kiwi OS:

- **Settings → Desktop & Dock**: turn on **Reduce motion** and turn off
  **Magnification** on slow PCs.
- Prefer the dark **Flow** wallpaper or a plain one; very large pictures as
  wallpaper use more memory.
- Install only the apps you use. Apps marked *From Debian* in the Store are
  smaller (they share libraries with the system); *From Flathub* apps bring
  their own libraries and the first one can add 300-900 MB.
- Games marked *Needs 3D acceleration* (SuperTuxKart, Luanti, Neverball,
  Stellarium, Godot...) need 3D acceleration in VirtualBox to be playable;
  2D games (SuperTux, Wesnoth, OpenTTD, Mindustry, Pixel Wheels...) run
  without it.

What Kiwi OS already does for you (nothing to set):

- Compressed memory (zram) as swap, tuned so the desktop stays responsive
  when memory gets full.
- If memory really runs out, the biggest web tab or app is closed before the
  whole desktop freezes (earlyoom); the desktop itself is never closed.
- Update checks never run during startup; the system log is kept small;
  shutdown never waits more than 15 seconds for a stuck program.
- Firefox unloads unused tabs when memory is low and uses fewer processes.
- The top bar follows network changes without running a script every few
  seconds; the Kiwi apps are compiled ahead of time so they open faster.
- Restart Kiwi OS from time to time after updates.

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
| A game or 3D app is very slow or does not open | Settings → Display → *Enable 3D Acceleration*; some 3D games stay slow in a VM |
| The desktop is slow | See [Best performance](#best-performance); check there is no green turtle in VirtualBox |
| The Store says there is not enough space | Remove apps you no longer use, empty the Trash, or enlarge the virtual disk (File → Tools → Virtual Media Manager) |
| The screen flickers or stays black with 3D on | Untick *Enable 3D Acceleration*, or in a terminal run `sudo touch /etc/kiwi/software-graphics` |
| Forgot the password | There is no recovery: delete the VM and install again |

To see what happens during start-up: Advanced options → *Show boot messages
(troubleshooting)*.
