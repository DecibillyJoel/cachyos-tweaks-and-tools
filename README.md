# cachyos-tweaks-and-tools

Small utilities for a CachyOS or Arch Linux desktop that runs KDE Plasma.

## What it does

Each directory holds one independent tool. Install only the ones you want.

| Tool | What it does | Needs root |
| --- | --- | --- |
| `fnatic-streak-mutemic/` | Toggles the Plasma microphone mute when you press the mute key on a Fnatic STREAK keyboard. | No |
| `cameractrls-fixes/restore-on-stream/` | Reloads your cameractrls preset every time the camera starts a video stream. | No |
| `cameractrls-fixes/preview-color/` | Fixes washed-out preview colors in cameractrls 0.6.10. | Yes |
| `sudo-konsole-session/` | Opens a Konsole window with a live sudo ticket, so you do not retype your password. | No |
| `runtime-pm-lock/` | Stops PCI, NVMe and USB devices from entering runtime power management. | Yes |
| `joescope/` | Runs a game under gamescope with settings tuned for frame rate. | No |

## Install

The package `cachyos-tweaks-and-tools` installs five of the six tools. It skips `cameractrls-fixes/preview-color`, which rebuilds an existing package.

Add the repository key:

```sh
curl -fsSLO https://decibillyjoel.github.io/cachyos-tweaks-and-tools/pacman-key.asc
sudo pacman-key --add pacman-key.asc
sudo pacman-key --lsign-key EB3C5E35F44F96EB4BDDBA3FE8071BE27F785DE7
```

Add the repository to `/etc/pacman.conf`:

```ini
[cachyos-tweaks-and-tools]
SigLevel = Required DatabaseOptional
Server = https://decibillyjoel.github.io/cachyos-tweaks-and-tools/x86_64
```

Then install:

```sh
sudo pacman -Syu cachyos-tweaks-and-tools
```

The package installs four scripts to `/usr/bin/`, three systemd units, one udev rule and one desktop entry.

### Build the package yourself

```sh
cd packaging
makepkg -f --nodeps --noconfirm
sudo pacman -U cachyos-tweaks-and-tools-*.pkg.tar.zst
```

## Use

- `fnatic-streak-mutemic` — enable `mutemic.service` as your user. The daemon then watches the keyboard.
- `cameractrls-fixes/restore-on-stream` — enable `cameractrls-restore-on-stream.service` as your user.
- `cameractrls-fixes/preview-color` — follow the patch instructions in that directory.
- `sudo-konsole-session` — start **Sudo Konsole Session** from the application launcher, or run `sudo-konsole-session` in a terminal.
- `runtime-pm-lock` — enable `performance-runtime-pm.service` as root. Read that README first, because the unit raises idle power use.
- `joescope` — run `joescope ./game` in place of the game binary.

Each directory has its own README with the full instructions:

- [`fnatic-streak-mutemic`](fnatic-streak-mutemic/README.md)
- [`cameractrls-fixes/restore-on-stream`](cameractrls-fixes/restore-on-stream/README.md)
- [`cameractrls-fixes/preview-color`](cameractrls-fixes/preview-color/README.md)
- [`sudo-konsole-session`](sudo-konsole-session/README.md)
- [`runtime-pm-lock`](runtime-pm-lock/README.md)
- [`joescope`](joescope/README.md)

## Uninstall

Stop the units first:

```sh
systemctl --user disable --now mutemic.service
systemctl --user disable --now cameractrls-restore-on-stream.service
sudo systemctl disable --now performance-runtime-pm.service
```

Then remove the package:

```sh
sudo pacman -R cachyos-tweaks-and-tools
```

## Notes

- `joescope` and `runtime-pm-lock` carry values tuned for one machine. Read their READMEs and adjust them for your hardware.
- `cameractrls-fixes/restore-on-stream` matches an Anker PowerConf C200 by default. Set `CAMERACTRLS_DEVICE` for a different camera.

## License

MIT for the files in this repository. The `cameractrls-fixes/preview-color` patch modifies GPL-3.0-only code, so that patch stays under GPL-3.0-only.
