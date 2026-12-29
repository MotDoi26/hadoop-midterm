#!/usr/bin/env python3
"""Generate realistic Apache Combined Log Format web server access logs.

Default: 2,000,000 lines (~250-270 MB), creating 4-5 HDFS blocks at 64 MB block size
so parallel execution across all 3 Hadoop worker nodes is clearly observable.
"""

import argparse
import os
import random
import time

NORMAL_IPS = [
    f"192.168.{i}.{j}" for i in range(1, 9) for j in range(10, 60)
] + [
    f"10.0.{i}.{j}" for i in range(1, 5) for j in range(20, 70)
]

# Simulated anomalous / high-frequency IPs (DDoS / credential stuffing / port scanning)
ANOMALY_IPS = [
    ("185.220.101.42", 0.065),   # Heavy API / login brute-force
    ("45.33.32.156", 0.045),     # Aggressive /admin & path scanner
    ("198.51.100.77", 0.030),    # High-rate scraper
]

ENDPOINTS_NORMAL = [
    ("/", 0.20),
    ("/api/products", 0.18),
    ("/search", 0.14),
    ("/static/app.js", 0.12),
    ("/static/style.css", 0.10),
    ("/api/cart", 0.09),
    ("/api/checkout", 0.07),
    ("/api/login", 0.06),
    ("/about", 0.04),
]

ENDPOINTS_ANOMALY = ["/api/login", "/admin", "/wp-login.php", "/api/users", "/.env"]

STATUS_NORMAL = [
    ("200", 0.78),
    ("304", 0.08),
    ("301", 0.04),
    ("404", 0.05),
    ("400", 0.02),
    ("500", 0.02),
    ("503", 0.01),
]

STATUS_ANOMALY = [
    ("403", 0.35),
    ("404", 0.35),
    ("401", 0.15),
    ("500", 0.10),
    ("200", 0.05),
]

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0.0.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) Firefox/133.0",
    "curl/8.7.1",
    "python-requests/2.32.3",
]

# Hourly traffic weights (00..23): morning work peak & evening shopping peak
HOUR_WEIGHTS = [
    1.2, 0.8, 0.6, 0.5, 0.6, 1.0,
    2.2, 4.0, 6.5, 8.5, 9.2, 8.0,
    7.0, 7.2, 7.5, 6.8, 6.2, 7.0,
    8.8, 10.5, 11.0, 9.5, 6.0, 3.0,
]


def build_weighted_table(items):
    values = [x[0] for x in items]
    weights = [x[1] for x in items]
    return values, weights


def generate_logs(output_path: str, num_lines: int, seed: int) -> None:
    random.seed(seed)
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    norm_ep_vals, norm_ep_w = build_weighted_table(ENDPOINTS_NORMAL)
    norm_st_vals, norm_st_w = build_weighted_table(STATUS_NORMAL)
    anom_st_vals, anom_st_w = build_weighted_table(STATUS_ANOMALY)
    hours = list(range(24))

    anom_total_prob = sum(p for _, p in ANOMALY_IPS)
    anom_ips = [ip for ip, _ in ANOMALY_IPS]
    anom_w = [p for _, p in ANOMALY_IPS]

    start = time.time()
    batch_size = 50_000
    written = 0

    with open(output_path, "w", encoding="utf-8", buffering=1024 * 1024) as f:
        while written < num_lines:
            n = min(batch_size, num_lines - written)
            r_anom = [random.random() < anom_total_prob for _ in range(n)]
            chosen_hours = random.choices(hours, weights=HOUR_WEIGHTS, k=n)
            chosen_norm_ips = random.choices(NORMAL_IPS, k=n)
            chosen_anom_ips = random.choices(anom_ips, weights=anom_w, k=n)
            chosen_norm_ep = random.choices(norm_ep_vals, weights=norm_ep_w, k=n)
            chosen_anom_ep = random.choices(ENDPOINTS_ANOMALY, k=n)
            chosen_norm_st = random.choices(norm_st_vals, weights=norm_st_w, k=n)
            chosen_anom_st = random.choices(anom_st_vals, weights=anom_st_w, k=n)
            chosen_ua = random.choices(USER_AGENTS, k=n)

            lines = []
            for i in range(n):
                is_anom = r_anom[i]
                ip = chosen_anom_ips[i] if is_anom else chosen_norm_ips[i]
                ep = chosen_anom_ep[i] if is_anom else chosen_norm_ep[i]
                st = chosen_anom_st[i] if is_anom else chosen_norm_st[i]
                method = "POST" if ep in ("/api/login", "/api/checkout", "/wp-login.php") else "GET"
                hh = chosen_hours[i]
                mm = random.randint(0, 59)
                ss = random.randint(0, 59)
                size = random.randint(180, 1500) if st != "200" else random.randint(512, 65536)
                ua = chosen_ua[i]
                lines.append(
                    f'{ip} - - [27/Dec/2026:{hh:02d}:{mm:02d}:{ss:02d} +0700] '
                    f'"{method} {ep} HTTP/1.1" {st} {size} "-" "{ua}"\n'
                )
            f.writelines(lines)
            written += n

    elapsed = time.time() - start
    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Generated {num_lines:,} log lines -> {output_path} ({size_mb:.2f} MB) in {elapsed:.2f}s")


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic Apache web access logs.")
    parser.add_argument(
        "--output",
        default=os.path.join("data", "web_access.log"),
        help="Output log file path (default: data/web_access.log)",
    )
    parser.add_argument(
        "--lines",
        type=int,
        default=2_000_000,
        help="Number of log lines to generate (default: 2,000,000 ~ 260 MB)",
    )
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility")
    args = parser.parse_args()
    generate_logs(args.output, args.lines, args.seed)


if __name__ == "__main__":
    main()
