#!/usr/bin/env python3
"""Reload C200 Preset 1 once after each observed USB video-stream start.

Watch sysfs only: do not capture video, hold the camera open, or repeatedly
overwrite controls during a stream. Shorter-than-poll-interval restarts can
be missed. The existing cameractrlsd continues to handle device connection.
"""

import logging
import os
from pathlib import Path
import stat
import subprocess  # nosec B404: runs the fixed /usr/bin/cameractrls binary with an argument list
import time


DEVICE_ENV = 'CAMERACTRLS_DEVICE'
DEVICE_PATTERN = 'usb-Anker_PowerConf_C200_*-video-index0'
POLL_SECONDS = 0.2
SETTLE_SECONDS = 1.0
DISCOVERY_SECONDS = 2.0


def resolve_device():
    """Return the capture node from the environment, else the one C200 match."""
    override = os.environ.get(DEVICE_ENV)
    if override:
        return Path(override)
    matches = sorted(Path('/dev/v4l/by-id').glob(DEVICE_PATTERN))
    if len(matches) != 1:
        raise RuntimeError(
            f'Expected one camera matching {DEVICE_PATTERN}, found {matches}. '
            f'Set {DEVICE_ENV} to the correct node.'
        )
    return matches[0]


def find_stream_state_file(device):
    """Resolve this camera's USB streaming interface, regardless of USB port."""
    info = device.stat()
    if not stat.S_ISCHR(info.st_mode):
        raise RuntimeError(f'Not a character device: {device}')
    sys_device = Path(
        f'/sys/dev/char/{os.major(info.st_rdev)}:{os.minor(info.st_rdev)}/device'
    ).resolve(strict=True)
    usb_device = sys_device.parent
    candidates = []
    for interface in usb_device.glob(f'{usb_device.name}:*'):
        if (interface / 'bInterfaceClass').read_text().strip() != '0e':
            continue
        if (interface / 'bInterfaceSubClass').read_text().strip() == '02':
            candidates.append(interface / 'bAlternateSetting')
    if len(candidates) != 1:
        raise RuntimeError(f'Expected one USB video-streaming interface: {candidates}')
    return candidates[0]


class StreamTrigger:
    """Debounce stream transitions; never reload continuously while active."""

    def __init__(self):
        self.state = None
        self.deadline = None

    def observe(self, state, now):
        if state != self.state:
            self.state = state
            self.deadline = now + SETTLE_SECONDS if state is not None else None
            return True
        return False

    def take_due(self, now):
        if self.deadline is not None and now >= self.deadline:
            self.deadline = None
            return True
        return False


def restore_preset(device):
    logging.info('Reloading full Preset 1 for %s', device.name)
    try:
        result = subprocess.run(  # nosec B603: arguments are a fixed list and one device path
            ['/usr/bin/cameractrls', '-d', str(device), '-c', 'preset=load_1'],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=15,
            env={**os.environ, 'PYTHONWARNINGS': 'ignore::DeprecationWarning'},
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        logging.error('Preset reload failed: %s', error)
        return
    # cameractrls can report control errors despite returning exit status zero.
    # Preserve its output instead of treating that status as proof of success.
    if result.stdout.strip():
        logging.warning('cameractrls output: %s', result.stdout.strip()[:4000])
    if result.returncode:
        logging.error('Preset reload exited with status %s', result.returncode)
    elif result.stdout.strip():
        logging.warning('Preset reload completed with messages; see above')
    else:
        logging.info('Preset 1 reload completed without reported errors')


def main():
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    logging.info('Watching C200 video-stream starts; no video is captured')
    trigger = StreamTrigger()
    device = None
    state_file = None
    next_discovery = 0.0
    last_discovery_error = None
    while True:
        now = time.monotonic()
        if state_file is None and now >= next_discovery:
            next_discovery = now + DISCOVERY_SECONDS
            try:
                device = resolve_device()
                state_file = find_stream_state_file(device)
                last_discovery_error = None
                logging.info('Watching %s', state_file)
            except (OSError, RuntimeError) as error:
                message = str(error)
                if message != last_discovery_error:
                    logging.info('Waiting for camera: %s', message)
                    last_discovery_error = message

        state = None
        if state_file is not None:
            try:
                alternate = int(state_file.read_text().strip())
                if alternate > 0:
                    state = (str(state_file), alternate)
            except (OSError, ValueError) as error:
                logging.info('Camera state unavailable: %s', error)
                state_file = None
                next_discovery = now + DISCOVERY_SECONDS

        if trigger.observe(state, now):
            if state is None:
                logging.info('Video stream stopped; waiting for the next start')
            else:
                logging.info('Video stream active; reloading preset in %.1f s', SETTLE_SECONDS)
        if trigger.take_due(now):
            restore_preset(device)
        time.sleep(POLL_SECONDS)


if __name__ == '__main__':
    main()