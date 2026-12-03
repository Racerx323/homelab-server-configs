#!/usr/bin/env python3
"""Render the fleet Mailrise reporter from the generic shell template."""
from pathlib import Path
import sys


def main():
    lines = Path(__file__).with_name('needrestart.sh').read_bytes().splitlines(keepends=True)
    marker = b'RECIPIENT="${RECIPIENT:-}"\n'
    if lines.count(marker) != 1:
        raise SystemExit('expected exactly one template RECIPIENT assignment')
    lines[lines.index(marker)] = b'RECIPIENT=notify@mailrise.xyz\n'
    sys.stdout.buffer.writelines(lines)


if __name__ == '__main__':
    main()
