# fnatic-streak-mutemic

Toggles the Plasma microphone mute when you press the mute key on a Fnatic STREAK keyboard.

## Why a daemon is needed

The mute key is not a keycode. It is one bit in a vendor HID report.

- The keyboard is USB `2f0e:0101` and exposes two HID interfaces.
- The keyboard interface declares report IDs 1, 2 and 3.
- Report ID 3 uses vendor usage page `0xff00`, with `REPORT_SIZE 1` and `REPORT_COUNT 128`.
- The kernel reads that report as constant padding. It has no usages, so `hid-input` builds no keymap and emits no `EV_KEY` and no `MSC_SCAN`.
- udev and hwdb cannot remap the key. `KEYBOARD_KEY_<scancode>=` only renames a code that the driver already produced.

The second interface carries 64-byte reports with no report ID. There the first byte is data, not an ID. Reading that interface caused spurious toggles, so the daemon checks the report descriptor and ignores it.

## How it works

1. Scan `/sys/class/hidraw` for the node whose `uevent` holds `HID_NAME=Fnatic Gear Fnatic Gear STREAK`.
2. Read that node's `report_descriptor` and keep the node only when it declares report ID 3.
3. Block in `select` on the node.
4. When report ID 3 arrives and byte 13 has bit `0x40` set, run `qdbus6 org.kde.kglobalaccel /component/kmix invokeShortcut mic_mute`.
5. On a read error or a closed node, go back to step 1.

The daemon toggles on the rising edge only. It uses `select` with a 2 s timeout, so it uses no measurable CPU while idle.

## Install

Add the repository first. See the top-level `README.md`.

```sh
sudo pacman -S cachyos-tweaks-and-tools
systemctl --user daemon-reload
systemctl --user enable --now mutemic.service
```

The package installs `mutemic-listener` to `/usr/bin/`, the unit to `/usr/lib/systemd/user/`, and the udev rule to `/usr/lib/udev/rules.d/`.

To install by hand instead:

```sh
install -Dm755 mutemic-listener ~/.local/bin/mutemic-listener
install -Dm644 mutemic.service ~/.config/systemd/user/mutemic.service
systemctl --user daemon-reload
systemctl --user enable --now mutemic.service
```

## Check it

```sh
journalctl --user -u mutemic.service -n 20
```

The journal shows `mutemic: watching /dev/hidraw3` when the keyboard is found. Press the mute key once and check that the Plasma microphone indicator changes.

## Change the binding

Edit `DBUS_COMMAND` in `mutemic-listener`. Any Plasma global shortcut works, for example `mic_mute`, `decrease_microphone_volume` or `increase_microphone_volume`. List the names with:

```sh
qdbus6 org.kde.kglobalaccel /component/kmix shortcutNames
```

## Other keyboards

Change `HID_NAME` to your keyboard's name from `/sys/class/hidraw/*/device/uevent`. Then find the report ID and the byte and bit that change when you press the key:

```sh
sudo evtest --grab /dev/hidrawN
```

If your keyboard emits a normal `EV_KEY` code, you do not need this daemon. Use a udev hwdb entry instead.
