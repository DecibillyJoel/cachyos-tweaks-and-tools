# runtime-pm-lock

A systemd unit that stops PCI, NVMe and USB devices from entering runtime power management.

## What it changes

The unit runs once at boot and applies four groups of settings.

1. Kernel module parameters, when the file is writable:
   - `/sys/module/pcie_aspm/parameters/policy` → `performance`
   - `/sys/module/usbcore/parameters/autosuspend` → `-1`
   - `/sys/module/nvme_core/parameters/default_ps_max_latency_us` → `0`
2. PCI device power control → `on` for the listed devices.
3. `nvme0` power control → `on`.
4. Every USB device and hub present at that moment → `on`.

`RemainAfterExit=yes` keeps the unit in the `active` state after the script ends.

## The hardcoded device list

The unit names three PCI addresses. They belong to one machine:

| Address | Device |
| --- | --- |
| `0000:02:00.0` | Realtek RTL8125 2.5GbE Ethernet |
| `0000:03:00.0` | MediaTek MT7922 Wi-Fi |
| `0000:04:00.0` | NVIDIA AD106 (GeForce RTX 4060 Ti) |

Change these for your own hardware. Run `lspci` and use the addresses you see. A wrong or absent address is skipped, so a stale list does no harm, but the devices you meant to lock stay unlocked.

## Limits

- USB devices that appear after boot are not locked. There is no udev rule here.
- The unit applies settings once. A driver reload can reset them.
- `pcie_aspm=performance` costs power. Expect a shorter battery life on a laptop.
- TLP also controls runtime power management and conflicts with `power-profiles-daemon`. Do not enable both.

## Install

Add the repository first. See the top-level `README.md`.

```sh
sudo pacman -S cachyos-tweaks-and-tools
sudo systemctl daemon-reload
sudo systemctl enable --now performance-runtime-pm.service
```

The package installs the unit to `/usr/lib/systemd/system/`. The unit hardcodes the PCI addresses `0000:02:00.0`, `0000:03:00.0` and `0000:04:00.0`. Change the unit for a different machine. Use a drop-in in `/etc/systemd/system/performance-runtime-pm.service.d/` so an upgrade does not overwrite it.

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
