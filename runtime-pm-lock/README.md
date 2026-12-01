# runtime-pm-lock

A systemd unit that stops PCI, NVMe and USB devices from entering runtime power management.

## What it changes

The unit runs once at boot and applies four groups of settings.

1. Kernel module parameters, when the file is writable:
   - `/sys/module/pcie_aspm/parameters/policy` → `performance`
   - `/sys/module/usbcore/parameters/autosuspend` → `-1`
   - `/sys/module/nvme_core/parameters/default_ps_max_latency_us` → `0`
2. Every PCI device present at that moment → `power/control` = `on`.
3. Every NVMe controller → `power/control` = `on`.
4. Every USB device and hub present at that moment → `power/control` = `on`.

`RemainAfterExit=yes` keeps the unit in the `active` state after the script ends.

## Which devices it locks

The unit reads `/sys/bus/pci/devices/*/power/control` and locks every entry. It needs no device list, so it works on any machine without an edit. Run `lspci` to see what you have.

Runtime power management lets the kernel suspend an idle device while the system stays awake. `power/control = auto` allows that. `power/control = on` keeps the device powered and ready.

## What it costs

- Idle power rises. This matters on a laptop and very little on a desktop.
- PCI bridges and Thunderbolt controllers stay powered. Link-level power saving stops.
- `pcie_aspm=performance` also costs power.
- Nothing breaks. `power/control` is a standard kernel knob, and some devices ignore it.

What you gain is a shorter resume path. A device that stays powered answers at once, so the first access after an idle period does not stall.

## Limits

- USB and PCI devices that appear after boot are not locked. There is no udev rule here.
- The unit applies settings once. A driver reload can reset them.
- TLP also controls runtime power management and conflicts with `power-profiles-daemon`. Do not enable both.

## Install

Add the repository first. See the top-level `README.md`.

```sh
sudo pacman -S cachyos-tweaks-and-tools
sudo systemctl daemon-reload
sudo systemctl enable --now performance-runtime-pm.service
```

The package installs the unit to `/usr/lib/systemd/system/`. The unit needs no device list. It locks every PCI, NVMe and USB device that exists at boot.

To install by hand instead:

```sh
sudo install -Dm644 performance-runtime-pm.service /etc/systemd/system/performance-runtime-pm.service
sudo systemctl daemon-reload
sudo systemctl enable --now performance-runtime-pm.service
```

## Check it

```sh
systemctl status performance-runtime-pm.service
cat /sys/module/pcie_aspm/parameters/policy
cat /sys/bus/pci/devices/0000:02:00.0/power/control
```

The last two commands show `performance` and `on`.

## Remove it

```sh
sudo systemctl disable --now performance-runtime-pm.service
sudo pacman -R cachyos-tweaks-and-tools
sudo systemctl daemon-reload
```

The settings stay until the next boot.

For a hand install, remove `/etc/systemd/system/performance-runtime-pm.service` instead of the package.
