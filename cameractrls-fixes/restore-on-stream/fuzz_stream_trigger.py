#!/usr/bin/env python3
"""Fuzz the StreamTrigger debounce state machine with atheris."""

import importlib.util
from pathlib import Path

import atheris

SCRIPT = Path(__file__).with_name('cameractrls-restore-on-stream.py')
SPEC = importlib.util.spec_from_file_location('restore_on_stream', SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_one_input(data):
    fdp = atheris.FuzzedDataProvider(data)
    trigger = MODULE.StreamTrigger()
    now = 0.0
    for _ in range(fdp.ConsumeIntInRange(0, 16)):
        state = None if fdp.ConsumeBool() else fdp.ConsumeUnicodeNoSurrogates(4)
        now += fdp.ConsumeFloatInRange(0.0, 5.0)
        changed = trigger.observe(state, now)
        assert trigger.state == state
        if changed:
            expected = None if state is None else now + MODULE.SETTLE_SECONDS
            assert trigger.deadline == expected
        assert trigger.observe(state, now) is False
        due = trigger.take_due(now)
        if due:
            assert trigger.deadline is None
        else:
            assert trigger.deadline is None or trigger.deadline > now


def main():
    atheris.Setup([__file__], test_one_input)
    atheris.Fuzz()


if __name__ == '__main__':
    main()
