# 🔒 wheeltrace-testbed-consumer

[![Regression](https://github.com/madangopalchowdari/wheeltrace-testbed-consumer/actions/workflows/test.yml/badge.svg)](https://github.com/madangopalchowdari/wheeltrace-testbed-consumer/actions/workflows/test.yml)

A uv project that exists to test [WheelTrace](https://github.com/madangopalchowdari/wheeltrace) from the side of someone who only uses
packages. It pins the real `cryptography 44.0.0` and `greenlet 3.1.1`.

## The case that matters most

PyPI's upload times say that greenlet 3.1.1 took 74 minutes to upload. `locks/during-upload` is what
uv writes if it may only see files from the first 33 minutes. It lacks the wheels for Alpine Linux
on ARM. Someone who locked at that moment would get a source build there and nowhere else, and the
lock would not say why. This is a reconstruction, not a lock that anyone reported.

## Inputs

| Folder | Content |
| --- | --- |
| `locks/` | Written by uv and never edited. `refresh_locks.py` makes them again |
| `snapshots/` | Captured from PyPI by WheelTrace |
| `derived/` | Made by `prepare.py` in each run: the same files with one deliberate change |
| `cases.toml` | 13 situations with the full expected answer |

The runner and the [results](https://github.com/madangopalchowdari/wheeltrace-regression/blob/results/README.md) are in
[wheeltrace-regression](https://github.com/madangopalchowdari/wheeltrace-regression).
The two packages have no connection with WheelTrace. Do not install from this project: the pinned
versions are old on purpose.
