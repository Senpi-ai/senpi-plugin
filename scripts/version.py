#!/usr/bin/env python3
"""Say whether one plugin version is newer than another.

  python3 scripts/version.py NEW OLD     exit 0 when NEW is newer than OLD,
                                         1 when it is the same or older,
                                         2 when either is not a version

A version is MAJOR.MINOR.PATCH with an optional -suffix of dot-separated
parts, as stage.py writes it (0.7.0-dev.12). Parts compare as numbers when
both are numbers, so 0.7.0-dev.10 is newer than 0.7.0-dev.9. A version with no
suffix is newer than the same version with one, as in semver.
"""
import re, sys

VERSION = re.compile(r"(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z]+(?:\.[0-9A-Za-z]+)*))?")


def key(text):
    m = VERSION.fullmatch(text)
    if not m:
        sys.stderr.write(f"not a version: {text!r}\n")
        sys.exit(2)
    core = tuple(int(n) for n in m.group(1, 2, 3))
    if m.group(4) is None:
        return core, (1,)  # no suffix: after every suffix of the same core
    # A number sorts before a word, and numbers by value, as semver orders them.
    parts = tuple((0, int(p), "") if p.isdigit() else (1, 0, p) for p in m.group(4).split("."))
    return core, (0, parts)


def main():
    if len(sys.argv) != 3:
        sys.stderr.write(__doc__)
        sys.exit(2)
    new, old = key(sys.argv[1]), key(sys.argv[2])
    sys.exit(0 if new > old else 1)


if __name__ == "__main__":
    main()
