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

## Read before you install

- `runtime-pm-lock` and `joescope` set values for this machine. Read the hardware notes in each README and change them for your own hardware.
- `cameractrls-fixes/restore-on-stream` matches an Anker PowerConf C200. Set `CAMERACTRLS_DEVICE` for a different camera.
- Every script here is a copy of a working local file. Test each item before you rely on it.

## License

MIT for the files in this repository. The `cameractrls-fixes/preview-color` patch modifies GPL-3.0-only code, so that patch stays under GPL-3.0-only.
