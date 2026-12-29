#!/usr/bin/env python3
"""Summarize Hadoop MapReduce output and generate publication-ready PNG charts
for the midterm report and presentation slides.

Usage:
  python scripts/plot_results.py --input results/weblog_output.txt
  python scripts/plot_results.py --input results/weblog_output.txt --t1 95.4 --t3 41.2
"""

import argparse
import os


def parse_output(path: str):
    ips = {}
    statuses = {}
    hours = {}
    endpoints = {}
    total_bytes = 0

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if "\t" not in line:
                continue
            key, val_s = line.split("\t", 1)
            val = int(val_s)
            if key.startswith("IP:"):
                ips[key[3:]] = val
            elif key.startswith("STATUS:"):
                statuses[key[7:]] = val
            elif key.startswith("HOUR:"):
                hours[key[5:]] = val
            elif key.startswith("ENDPOINT:"):
                endpoints[key[9:]] = val
            elif key == "BYTES:TOTAL":
                total_bytes = val

    return ips, statuses, hours, endpoints, total_bytes


def print_summary(ips, statuses, hours, endpoints, total_bytes):
    total_reqs = sum(statuses.values())
    print("\n================ WEB LOG ANALYTICS SUMMARY ================")
    print(f"Total Requests Processed : {total_reqs:,}")
    print(f"Total Bandwidth Served   : {total_bytes / (1024**3):.2f} GB ({total_bytes:,} bytes)")

    print("\n--- Top 10 Client IPs ---")
    for ip, cnt in sorted(ips.items(), key=lambda x: x[1], reverse=True)[:10]:
        pct = (cnt / total_reqs * 100) if total_reqs else 0
        flag = "  <-- ANOMALOUS TRAFFIC" if pct > 2.0 else ""
        print(f"  {ip:<18} {cnt:>10,}  ({pct:5.2f}%){flag}")

    print("\n--- HTTP Status Code Distribution ---")
    for code, cnt in sorted(statuses.items()):
        pct = (cnt / total_reqs * 100) if total_reqs else 0
        print(f"  HTTP {code:<5} {cnt:>10,}  ({pct:5.2f}%)")

    print("\n--- Top 10 Requested Endpoints ---")
    for ep, cnt in sorted(endpoints.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {ep:<20} {cnt:>10,}")
    print("===========================================================\n")


def generate_charts(ips, statuses, hours, out_dir: str, t1: float | None, t3: float | None):
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("Note: matplotlib is not installed. Run 'pip install matplotlib' to generate PNG charts.")
        return

    os.makedirs(out_dir, exist_ok=True)
    plt.rcParams.update({"font.size": 10, "figure.dpi": 150})

    # Chart 1: Top 10 Client IPs (highlighting anomalous IPs)
    top_ips = sorted(ips.items(), key=lambda x: x[1], reverse=True)[:10]
    total_reqs = sum(statuses.values()) or 1
    labels = [x[0] for x in reversed(top_ips)]
    counts = [x[1] for x in reversed(top_ips)]
    colors = ["#d62728" if (c / total_reqs) > 0.02 else "#1f77b4" for c in counts]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(labels, counts, color=colors)
    ax.set_title("Top 10 Client IPs by Request Volume (Red = Anomalous Activity)")
    ax.set_xlabel("Number of Requests")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "chart1_top_ips.png"))
    plt.close(fig)

    # Chart 2: HTTP Status Code Distribution
    st_items = sorted(statuses.items())
    st_labels = [k for k, _ in st_items]
    st_vals = [v for _, v in st_items]
    st_colors = [
        "#2ca02c" if k.startswith("2") else ("#ff7f0e" if k.startswith("3") else "#d62728")
        for k, _ in st_items
    ]
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    bars = ax.bar(st_labels, st_vals, color=st_colors)
    ax.set_title("HTTP Status Code Distribution")
    ax.set_xlabel("HTTP Status Code")
    ax.set_ylabel("Request Count")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h, f"{h:,}", ha="center", va="bottom", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "chart2_status_codes.png"))
    plt.close(fig)

    # Chart 3: Hourly Traffic Pattern
    h_keys = [f"{h:02d}" for h in range(24)]
    h_vals = [hours.get(k, 0) for k in h_keys]
    fig, ax = plt.subplots(figsize=(8.5, 4.0))
    ax.plot(h_keys, h_vals, marker="o", linewidth=2, color="#1f77b4")
    ax.fill_between(range(24), h_vals, alpha=0.15, color="#1f77b4")
    ax.set_title("Hourly Web Traffic Pattern (24-Hour Distribution)")
    ax.set_xlabel("Hour of Day (UTC+7)")
    ax.set_ylabel("Requests")
    ax.grid(True, linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "chart3_hourly_traffic.png"))
    plt.close(fig)

    # Chart 4: Parallelism Benchmark (1 Worker vs. 3 Workers)
    if t1 is not None and t3 is not None:
        speedup = t1 / t3 if t3 > 0 else 0
        fig, ax = plt.subplots(figsize=(6.5, 4.2))
        bars = ax.bar(
            ["1 Worker Node\n(1 DN + 1 NM)", "3 Worker Nodes\n(3 DNs + 3 NMs)"],
            [t1, t3],
            color=["#7f7f7f", "#2ca02c"],
            width=0.5,
        )
        ax.set_title(f"Parallel Execution Benchmark (Speedup: {speedup:.2f}x)")
        ax.set_ylabel("Execution Time (seconds — lower is better)")
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h, f"{h:.1f}s", ha="center", va="bottom", fontweight="bold")
        fig.tight_layout()
        fig.savefig(os.path.join(out_dir, "chart4_benchmark.png"))
        plt.close(fig)

    print(f"Charts saved to: {os.path.abspath(out_dir)}")


def main():
    parser = argparse.ArgumentParser(description="Summarize Hadoop output and generate charts.")
    parser.add_argument("--input", default=os.path.join("results", "weblog_output.txt"))
    parser.add_argument("--out-dir", default=os.path.join("results", "charts"))
    parser.add_argument("--t1", type=float, default=None, help="1-Worker execution time (seconds)")
    parser.add_argument("--t3", type=float, default=None, help="3-Worker execution time (seconds)")
    args = parser.parse_args()

    ips, statuses, hours, endpoints, total_bytes = parse_output(args.input)
    print_summary(ips, statuses, hours, endpoints, total_bytes)
    generate_charts(ips, statuses, hours, args.out_dir, args.t1, args.t3)


if __name__ == "__main__":
    main()
