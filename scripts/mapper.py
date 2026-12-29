#!/usr/bin/env python
"""Hadoop Streaming Mapper for Large-Scale Apache Web Access Log Analytics.

Compatible with both Python 2.7 (built into apache/hadoop:3.4.1) and Python 3.x.

Input line format (Apache Combined Log Format):
  192.168.1.10 - - [27/Dec/2026:19:42:11 +0700] "GET /api/products HTTP/1.1" 200 4096 "-" "Mozilla/5.0"

Emits tabbed key-value pairs for four analytical dimensions in a single pass:
  - IP:<client_ip>        -> 1
  - STATUS:<http_code>    -> 1
  - HOUR:<00..23>         -> 1
  - ENDPOINT:<url_path>   -> 1
  - BYTES:TOTAL           -> <response_bytes>
"""

import sys


def main():
    out = sys.stdout.write
    for line in sys.stdin:
        parts = line.split()
        # Minimum tokens: ip - - [timestamp tz] "METHOD PATH PROTO" status bytes
        if len(parts) < 10:
            continue

        ip = parts[0]
        # parts[3] looks like "[27/Dec/2026:19:42:11"
        ts = parts[3]
        colon_idx = ts.find(":")
        hour = ts[colon_idx + 1 : colon_idx + 3] if colon_idx != -1 else "00"

        endpoint = parts[6]
        status = parts[8]
        size_str = parts[9]

        out("IP:%s\t1\n" % ip)
        out("STATUS:%s\t1\n" % status)
        out("HOUR:%s\t1\n" % hour)
        out("ENDPOINT:%s\t1\n" % endpoint)
        if size_str.isdigit():
            out("BYTES:TOTAL\t%s\n" % size_str)


if __name__ == "__main__":
    main()
