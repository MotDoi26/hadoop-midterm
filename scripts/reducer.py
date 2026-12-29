#!/usr/bin/env python
"""Hadoop Streaming Combiner & Reducer for Web Access Log Analytics.

Compatible with both Python 2.7 (built into apache/hadoop:3.4.1) and Python 3.x.
Aggregates integer counts/byte sums for sorted keys emitted by mapper.py.
Safe to use as both -combiner and -reducer.
"""

import sys


def main():
    current_key = None
    current_sum = 0
    out = sys.stdout.write

    for line in sys.stdin:
        tab_idx = line.find("\t")
        if tab_idx == -1:
            continue

        key = line[:tab_idx]
        try:
            value = int(line[tab_idx + 1 :])
        except ValueError:
            continue

        if key == current_key:
            current_sum += value
        else:
            if current_key is not None:
                out("%s\t%d\n" % (current_key, current_sum))
            current_key = key
            current_sum = value

    if current_key is not None:
        out("%s\t%d\n" % (current_key, current_sum))


if __name__ == "__main__":
    main()
