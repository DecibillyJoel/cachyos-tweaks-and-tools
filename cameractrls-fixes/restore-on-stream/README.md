# cameractrls restore-on-stream

Reloads a cameractrls preset each time the camera starts a video stream.

## The problem

Upstream `cameractrlsd` watches `/dev` with inotify and reacts to `IN_CREATE` only. It loads `preset=load_1` when the device node appears. It does not react when an application opens the camera and starts a stream.

Many cameras reset their controls when a stream starts. Auto exposure, auto white balance and focus then replace your preset, and the image changes as soon as you join a call.

## How it works

1. Resolve the camera's capture node. The script uses `$CAMERACTRLS_DEVICE` when set, else the single `/dev/v4l/by-id/usb-Anker_PowerConf_C200_*-video-index0` match.
2. Follow the node's sysfs path to the USB device and find its video-streaming interface. That interface has `bInterfaceClass` `0e` and `bInterfaceSubClass` `02`.
3. Read that interface's `bAlternateSetting` file every 0.2 s. A value above zero means a stream is active.
4. On a transition from zero to a non-zero value, wait 1 s and run `cameractrls -d <node> -c preset=load_1` once.
5. When the value returns to zero, log the stop and wait for the next start.

The script reads sysfs only. It never captures video and never holds the camera open.

## Limits

- A stream that starts and stops inside one 0.2 s poll is missed.
- The script needs exactly one matching video-streaming interface. It stops with a clear message when the match count is not one.

## Install

Add the repository first. See the top-level `README.md`.

```sh
sudo pacman -S cachyos-tweaks-and-tools
systemctl --user daemon-reload
systemctl --user enable --now cameractrls-restore-on-stream.service
```

The package installs the script to `/usr/bin/` and the unit to `/usr/lib/systemd/user/`. The unit stays disabled until you enable it.

To install by hand instead:

```sh
install -Dm755 cameractrls-restore-on-stream.py ~/.local/bin/cameractrls-restore-on-stream.py
install -Dm644 cameractrls-restore-on-stream.service ~/.config/systemd/user/cameractrls-restore-on-stream.service
systemctl --user daemon-reload
systemctl --user enable --now cameractrls-restore-on-stream.service
```

## Configure

Use another camera:

```sh
systemctl --user edit cameractrls-restore-on-stream.service
```

```ini
[Service]
Environment=CAMERACTRLS_DEVICE=/dev/v4l/by-id/usb-Your_Camera-video-index0
```

Use another preset: change `preset=load_1` in `restore_preset()`.

## Check it

```sh
journalctl --user -u cameractrls-restore-on-stream.service -f
```

Open the camera in any application. The journal shows `Video stream active; reloading preset in 1.0 s`, then the `cameractrls` output.
