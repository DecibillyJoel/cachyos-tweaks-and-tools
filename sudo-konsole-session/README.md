# sudo-konsole-session

Opens a Konsole window with a live sudo ticket, so you do not type a password again for every command.

## The problem

A sudo ticket lasts 15 minutes by default and belongs to the terminal that created it. A second Konsole tab does not share it. Long admin sessions then need the password again and again.

## How it works

1. Run `sudo -v` once and let you authenticate.
2. Start a keepalive loop in the background. It runs `sudo -n true` every 60 s and exits when the ticket is gone.
3. Start your login shell.
4. When the shell exits, stop the keepalive and run `sudo -k` to invalidate the ticket.

The ticket is refreshed while the shell is open and removed when the shell closes. A shell that crashes leaves the ticket to expire on its own.

## Install

Add the repository first. See the top-level `README.md`.

```sh
sudo pacman -S cachyos-tweaks-and-tools
```

The package installs `sudo-konsole-session` to `/usr/bin/` and the desktop entry to `/usr/share/applications/`. No `PATH` change is needed.

To install by hand instead:

```sh
install -Dm755 sudo-konsole-session ~/.local/bin/sudo-konsole-session
install -Dm644 "Sudo Konsole Session.desktop" ~/.local/share/applications/"Sudo Konsole Session.desktop"
update-desktop-database ~/.local/share/applications
```

`~/.local/bin` must be on `PATH` for the desktop entry to find the script.

## Use

- Start `Sudo Konsole Session` from the application launcher.
- Or run `sudo-konsole-session` in any terminal.

Options: `--help` prints the usage text. Any other argument exits with status 2.

## Note

The script runs `sudo -k` on exit, so the ticket does not outlive the window. Close the window when you finish admin work.
