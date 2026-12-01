# cachyos-tweaks-and-tools

Small Linux utilities written for a CachyOS desktop. Each directory is an independent item. You can install one item without the others.

## Items

| Directory | What it does | Needs root |
| --- | --- | --- |
| `fnatic-streak-mutemic/` | Toggles the Plasma microphone mute when you press the mute key on a Fnatic STREAK keyboard. | No |
| `cameractrls-fixes/restore-on-stream/` | Reloads a cameractrls preset each time the camera starts a video stream. | No |
| `cameractrls-fixes/preview-color/` | Patch and PKGBUILD that fix washed-out preview colors in cameractrls 0.6.10. | Yes |
| `sudo-konsole-session/` | Starts an interactive shell in a Konsole tab with a live sudo ticket. | No |
| `runtime-pm-lock/` | systemd unit that stops PCI, NVMe and USB devices from entering runtime power management. | Yes |
| `joescope/` | Wrapper that runs a game under gamescope with a performance-oriented environment. | No |

## Install index

- `fnatic-streak-mutemic` → [README](fnatic-streak-mutemic/README.md)
- `cameractrls-fixes/restore-on-stream` → [README](cameractrls-fixes/restore-on-stream/README.md)
- `cameractrls-fixes/preview-color` → [README](cameractrls-fixes/preview-color/README.md)
- `sudo-konsole-session` → [README](sudo-konsole-session/README.md)
- `runtime-pm-lock` → [README](runtime-pm-lock/README.md)
- `joescope` → [README](joescope/README.md)

## Pacman package

`packaging/PKGBUILD` builds one package named `cachyos-tweaks-and-tools`. The package installs four scripts and one system unit: `joescope`, `sudo-konsole-session`, `mutemic-listener`, `cameractrls-restore-on-stream.py`, and `performance-runtime-pm.service`. It also installs the two user units, the Fnatic udev rule, and the Konsole desktop entry. `cameractrls-fixes/preview-color` stays out of the package, because it repacks an already built package.

Build the package locally:

```
cd packaging
makepkg -f --nodeps --noconfirm
```

Signed packages go to a pacman repository. Add the key first:

```
curl -fsSLO https://decibillyjoel.github.io/cachyos-tweaks-and-tools/pacman-key.asc
sudo pacman-key --add pacman-key.asc
sudo pacman-key --lsign-key EB3C5E35F44F96EB4BDDBA3FE8071BE27F785DE7
```

Then add the repository to `/etc/pacman.conf`:

```
[cachyos-tweaks-and-tools]
SigLevel = Required DatabaseOptional
Server = https://decibillyjoel.github.io/cachyos-tweaks-and-tools/x86_64
```

Then install the package:

```
sudo pacman -S cachyos-tweaks-and-tools
```

`performance-runtime-pm.service` locks runtime power management for every PCI, NVMe and USB device. It raises idle power use. Read the unit README before you enable it.

## Read before you install

- `runtime-pm-lock` and `joescope` set values for this machine. Read the hardware notes in each README and change them for your own hardware.
- `cameractrls-fixes/restore-on-stream` matches an Anker PowerConf C200. Set `CAMERACTRLS_DEVICE` for a different camera.
- Every script here is a copy of a working local file. Test each item before you rely on it.

## License

MIT for the files in this repository. The `cameractrls-fixes/preview-color` patch modifies GPL-3.0-only code, so that patch stays under GPL-3.0-only.
