#!/usr/bin/env python3
"""Generate clean, publication-grade PNG architecture diagrams and upgraded
benchmark charts for the Apache Hadoop midterm report and slides.
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAG_DIR = os.path.join(BASE, "results", "diagrams")
CHART_DIR = os.path.join(BASE, "results", "charts")
os.makedirs(DIAG_DIR, exist_ok=True)
os.makedirs(CHART_DIR, exist_ok=True)


def box(ax, x, y, w, h, title, subtitle="", fc="#EBF3FA", ec="#1F4E79", tc="#0F2C4C", title_size=10, sub_size=8.2, lw=1.6):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        facecolor=fc, edgecolor=ec, linewidth=lw
    )
    ax.add_patch(patch)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.65, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=tc)
        ax.text(x + w / 2, y + h * 0.30, subtitle, ha="center", va="center",
                fontsize=sub_size, color="#333333")
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=tc)


def arrow(ax, x1, y1, x2, y2, label="", color="#2F5597", style="->", ls="-", lw=1.5, lx=0, ly=0):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle=style, color=color, lw=lw, linestyle=ls, shrinkA=2, shrinkB=2)
    )
    if label:
        mx, my = (x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly
        ax.text(mx, my, label, ha="center", va="center", fontsize=8,
                color=color, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.88))


def make_diag1_ecosystem():
    fig, ax = plt.subplots(figsize=(9.2, 5.0), dpi=180)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.text(5, 5.9, "Apache Hadoop Core Architecture & Ecosystem Stack",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#1B365D")

    # Top: Ecosystem tools
    box(ax, 0.3, 4.4, 2.1, 1.0, "Data Ingestion", "Apache Flume, Sqoop\nApache Kafka", fc="#FFF4E5", ec="#D97706", tc="#92400E")
    box(ax, 2.7, 4.4, 2.1, 1.0, "SQL & Querying", "Apache Hive, Pig\nPresto / Trino", fc="#FFF4E5", ec="#D97706", tc="#92400E")
    box(ax, 5.1, 4.4, 2.1, 1.0, "NoSQL & ML", "Apache HBase\nSpark MLlib, Mahout", fc="#FFF4E5", ec="#D97706", tc="#92400E")
    box(ax, 7.5, 4.4, 2.2, 1.0, "Coordination", "Apache ZooKeeper\nOozie, Ambari", fc="#FFF4E5", ec="#D97706", tc="#92400E")

    # Processing layer
    box(ax, 0.3, 3.0, 4.5, 1.0, "Hadoop MapReduce (Batch Parallel Processing)",
        "Java Native API & Hadoop Streaming (Python / C++)", fc="#E6F4EA", ec="#1E7E34", tc="#14532D")
    box(ax, 5.1, 3.0, 4.6, 1.0, "Alternative Engines on YARN",
        "Apache Spark (In-Memory), Apache Tez, Apache Flink", fc="#E8F0FE", ec="#1D4ED8", tc="#1E3A8A")

    # YARN layer
    box(ax, 0.3, 1.85, 9.4, 0.85, "Hadoop YARN (Yet Another Resource Negotiator)",
        "ResourceManager  |  NodeManagers  |  ApplicationMasters  |  Resource Containers (RAM & vCores)",
        fc="#F3E8FF", ec="#7E22CE", tc="#581C87")

    # HDFS layer
    box(ax, 0.3, 0.95, 9.4, 0.72, "HDFS (Hadoop Distributed File System)",
        "NameNode (Metadata)  +  DataNodes (Distributed 64/128 MB Replicated Blocks)",
        fc="#E0F2FE", ec="#0369A1", tc="#0C4A6E")

    # Common layer
    box(ax, 0.3, 0.15, 9.4, 0.62, "Hadoop Common — Shared Java Libraries, RPC, Serialization & OS Abstractions",
        fc="#F1F5F9", ec="#475569", tc="#1E293B", title_size=9.5)

    fig.tight_layout()
    fig.savefig(os.path.join(DIAG_DIR, "diag1_hadoop_ecosystem.png"), bbox_inches="tight")
    plt.close(fig)


def make_diag2_hdfs():
    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=180)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.text(5, 5.9, "HDFS Master-Worker Architecture & 3x Block Replication Pipeline",
            ha="center", va="center", fontsize=12.5, fontweight="bold", color="#1B365D")

    # Client
    box(ax, 0.3, 3.7, 2.2, 1.5, "HDFS Client",
        "web_access.log\n(243.81 MB = 4 Blocks\n@ 64 MB each)",
        fc="#FEF3C7", ec="#D97706", tc="#92400E")

    # NameNode
    box(ax, 3.6, 3.8, 3.0, 1.4, "NameNode (Master)",
        "In-Memory Namespace\nFsImage + EditLog\nBlock-to-DataNode Map",
        fc="#DBEAFE", ec="#1D4ED8", tc="#1E3A8A")

    # Secondary / Standby
    box(ax, 7.3, 3.9, 2.4, 1.2, "JobHistory / Standby",
        "Metadata Checkpointing\n& Cluster Monitoring",
        fc="#F1F5F9", ec="#475569", tc="#1E293B")

    # 3 DataNodes
    box(ax, 0.5, 0.5, 2.7, 1.9, "DataNode 1 (worker1)",
        "172.18.0.5:9866\n[B0] [B1] [B2] [B3]\nUsed: 245.74 MB",
        fc="#DCFCE7", ec="#15803D", tc="#14532D")
    box(ax, 3.65, 0.5, 2.7, 1.9, "DataNode 2 (worker2)",
        "172.18.0.4:9866\n[B0] [B1] [B2] [B3]\nUsed: 245.74 MB",
        fc="#DCFCE7", ec="#15803D", tc="#14532D")
    box(ax, 6.8, 0.5, 2.7, 1.9, "DataNode 3 (worker3)",
        "172.18.0.3:9866\n[B0] [B1] [B2] [B3]\nUsed: 245.74 MB",
        fc="#DCFCE7", ec="#15803D", tc="#14532D")

    # Arrows
    arrow(ax, 2.52, 4.65, 3.58, 4.65, "1. Metadata Lookup", color="#1D4ED8", ly=0.25)
    arrow(ax, 3.58, 4.2, 2.52, 4.2, "2. Block Locations", color="#1D4ED8", ly=-0.25)
    arrow(ax, 7.28, 4.5, 6.62, 4.5, "Checkpoint", color="#475569", ls="--", ly=0.25)

    # Write pipeline
    arrow(ax, 1.4, 3.68, 1.6, 2.45, "3. Direct Data\nRead/Write", color="#B45309", lx=-0.7)
    arrow(ax, 3.22, 1.45, 3.63, 1.45, "Rep 2", color="#15803D", ly=0.25)
    arrow(ax, 6.37, 1.45, 6.78, 1.45, "Rep 3", color="#15803D", ly=0.25)

    # Heartbeats
    arrow(ax, 2.2, 2.45, 4.3, 3.78, "Heartbeat (3s)", color="#6B7280", ls="--", lx=-0.2, ly=0.25)
    arrow(ax, 5.0, 2.45, 5.0, 3.78, "Block Reports", color="#6B7280", ls="--", lx=0.65)
    arrow(ax, 7.8, 2.45, 5.9, 3.78, "Heartbeat (3s)", color="#6B7280", ls="--", lx=0.4, ly=0.2)

    fig.tight_layout()
    fig.savefig(os.path.join(DIAG_DIR, "diag2_hdfs_architecture.png"), bbox_inches="tight")
    plt.close(fig)


def make_diag3_mapreduce():
    fig, ax = plt.subplots(figsize=(9.8, 4.8), dpi=180)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 5.5)
    ax.axis("off")

    ax.text(5.3, 5.2, "MapReduce Parallel Execution Pipeline with Combiner Optimization (Experiment 1)",
            ha="center", va="center", fontsize=11.8, fontweight="bold", color="#1B365D")

    # Stage 1: HDFS Splits
    box(ax, 0.2, 0.8, 1.6, 3.8, "HDFS Input",
        "web_access.log\n2,000,000 lines\n243.81 MB\n\n4 Splits\n(64 MB each)",
        fc="#E0F2FE", ec="#0369A1", tc="#0C4A6E", sub_size=7.8)

    # Stage 2: Mappers
    for idx, y in enumerate([3.7, 2.75, 1.8, 0.85]):
        box(ax, 2.2, y, 1.65, 0.72, f"Mapper {idx+1}", "python mapper.py\n(Data-Local)",
            fc="#DCFCE7", ec="#15803D", tc="#14532D", title_size=9, sub_size=7.4)
        arrow(ax, 1.82, y + 0.36, 2.18, y + 0.36, color="#0369A1", lw=1.2)

    # Stage 3: Combiners
    box(ax, 4.25, 0.85, 1.75, 3.57, "Local Combiner",
        "python reducer.py\n\n10,000,000 records\n(150.76 MB)\n   |\n   v\n2,600 records\n(53.2 KB)\n\n-99.97% Shuffle!",
        fc="#FEF3C7", ec="#D97706", tc="#92400E", title_size=9.5, sub_size=7.8)
    for y in [3.7, 2.75, 1.8, 0.85]:
        arrow(ax, 3.87, y + 0.36, 4.23, y + 0.36, color="#15803D", lw=1.2)

    # Stage 4: Shuffle & Sort
    box(ax, 6.35, 1.3, 1.35, 2.7, "Shuffle\n& Sort",
        "Hash Partition\nby Key\n(IP, STATUS,\nHOUR, ENDPOINT)",
        fc="#F3E8FF", ec="#7E22CE", tc="#581C87", title_size=9.5, sub_size=7.4)
    arrow(ax, 6.02, 2.65, 6.33, 2.65, color="#D97706", lw=1.6)

    # Stage 5: Reducers
    for idx, y in enumerate([3.4, 2.25, 1.1]):
        box(ax, 8.05, y, 1.2, 0.85, f"Reducer {idx+1}", "reducer.py",
            fc="#DBEAFE", ec="#1D4ED8", tc="#1E3A8A", title_size=8.8, sub_size=7.4)
        arrow(ax, 7.72, 2.65, 8.03, y + 0.42, color="#7E22CE", lw=1.2)

    # Stage 6: Output
    box(ax, 9.5, 1.3, 0.95, 2.7, "HDFS\nOutput",
        "part-00000\npart-00001\npart-00002\n(650 keys\n12.9 KB)",
        fc="#E0F2FE", ec="#0369A1", tc="#0C4A6E", title_size=8.8, sub_size=7.0)
    for y in [3.4, 2.25, 1.1]:
        arrow(ax, 9.27, y + 0.42, 9.48, 2.65, color="#1D4ED8", lw=1.2)

    # Bottom YARN bar
    box(ax, 0.2, 0.08, 10.25, 0.48,
        "YARN ResourceManager & ApplicationMaster: Dynamic Container Allocation (512 MB RAM / task) + Automatic Fault Recovery",
        fc="#F8FAFC", ec="#64748B", tc="#334155", title_size=8.3)

    fig.tight_layout()
    fig.savefig(os.path.join(DIAG_DIR, "diag3_yarn_mapreduce.png"), bbox_inches="tight")
    plt.close(fig)


def make_diag4_docker_cluster():
    fig, ax = plt.subplots(figsize=(9.5, 5.3), dpi=180)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.3)
    ax.axis("off")

    ax.text(5, 6.0, "Experimental 4-Node Multi-Node Apache Hadoop 3.4.1 Cluster (Docker Compose)",
            ha="center", va="center", fontsize=12, fontweight="bold", color="#1B365D")

    # Host wrapper
    outer = FancyBboxPatch((0.2, 0.2), 9.6, 5.4, boxstyle="round,pad=0.04,rounding_size=0.1",
                           facecolor="#F8FAFC", edgecolor="#94A3B8", linewidth=1.5, linestyle="--")
    ax.add_patch(outer)
    ax.text(5, 5.42, "Host Machine: Windows 11 AMD64 (12 vCores, 16 GB RAM) — Docker Desktop (WSL 2) — Bridge Network: hadoop-net",
            ha="center", va="center", fontsize=8.3, fontweight="bold", color="#475569")

    # Master Node
    box(ax, 2.4, 3.3, 5.2, 1.85, "hadoop-master (172.18.0.2)",
        "HDFS NameNode (Web UI :9870 | RPC :9000)\nYARN ResourceManager (Web UI :8088)\nMapReduce JobHistoryServer (Web UI :19888)\nShared Mounts: /workspace/{data, scripts, results}",
        fc="#DBEAFE", ec="#1D4ED8", tc="#1E3A8A", title_size=10.5, sub_size=8.2)

    # 3 Workers
    workers = [
        (0.45, "hadoop-worker1 (172.18.0.5)", "DataNode (:9864) + NodeManager (:8042)\nYARN Budget: 2 GB RAM, 2 vCores\nVolume: datanode1_data"),
        (3.55, "hadoop-worker2 (172.18.0.4)", "DataNode (:9865) + NodeManager (:8043)\nYARN Budget: 2 GB RAM, 2 vCores\nVolume: datanode2_data"),
        (6.65, "hadoop-worker3 (172.18.0.3)", "DataNode (:9866) + NodeManager (:8044)\nYARN Budget: 2 GB RAM, 2 vCores\nVolume: datanode3_data"),
    ]
    for x, title, sub in workers:
        box(ax, x, 0.55, 2.9, 1.85, title, sub, fc="#DCFCE7", ec="#15803D", tc="#14532D", title_size=9.0, sub_size=7.6)
        arrow(ax, x + 1.45, 2.42, 5.0, 3.28, color="#1E40AF", style="<->", lw=1.4)

    ax.text(5.0, 2.86, "HDFS Heartbeats, Block Replication & YARN Container Scheduling",
            ha="center", va="center", fontsize=8.2, fontweight="bold", color="#1E40AF",
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#BFDBFE"))

    fig.tight_layout()
    fig.savefig(os.path.join(DIAG_DIR, "diag4_docker_cluster.png"), bbox_inches="tight")
    plt.close(fig)


def make_upgraded_benchmark_charts():
    plt.rcParams.update({"font.size": 10, "figure.dpi": 180})

    # Chart 4: Grouped comparison of Wall-Clock Time vs Pure MapReduce Elapsed Time
    fig, ax = plt.subplots(figsize=(8.0, 4.4))
    categories = ["Total Wall-Clock Time\n(incl. Client & YARN Setup)", "Pure MapReduce Elapsed Time\n(JobHistory Measured)"]
    seq_vals = [49.0, 36.0]
    par_vals = [27.0, 17.0]

    x = [0, 1]
    w = 0.32
    b1 = ax.bar([i - w / 2 for i in x], seq_vals, width=w, label="Sequential Baseline (1 Map Slot, 1 Reduce)", color="#64748B")
    b2 = ax.bar([i + w / 2 for i in x], par_vals, width=w, label="Parallel 3-Worker Cluster (4 Maps, 3 Reduces)", color="#16A34A")

    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.set_ylabel("Execution Time (seconds — lower is better)")
    ax.set_title("Experiment 3: Parallel Execution Performance (2,000,000 Web Log Lines)")
    ax.set_ylim(0, 60)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(loc="upper right", frameon=True)

    for bar in b1:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 1.0, f"{h:.0f}s", ha="center", va="bottom", fontweight="bold", color="#334155")
    for idx, bar in enumerate(b2):
        h = bar.get_height()
        spd = seq_vals[idx] / par_vals[idx]
        ax.text(bar.get_x() + bar.get_width() / 2, h + 1.0, f"{h:.0f}s\n({spd:.2f}x faster)",
                ha="center", va="bottom", fontweight="bold", color="#15803D")

    fig.tight_layout()
    fig.savefig(os.path.join(CHART_DIR, "chart4_benchmark.png"))
    plt.close(fig)

    # Chart 5: TestDFSIO Read vs Write Throughput
    fig, ax = plt.subplots(figsize=(7.5, 4.1))
    ops = ["TestDFSIO Write\n(192 MB x 3 Replicas)", "TestDFSIO Read\n(192 MB, 100% Data-Local)"]
    throughput = [9.80, 88.97]
    avg_io = [9.90, 155.33]

    x = [0, 1]
    w = 0.32
    b1 = ax.bar([i - w / 2 for i in x], throughput, width=w, label="Aggregate Throughput (MB/s)", color="#2563EB")
    b2 = ax.bar([i + w / 2 for i in x], avg_io, width=w, label="Average Task I/O Rate (MB/s)", color="#0EA5E9")

    ax.set_xticks(x)
    ax.set_xticklabels(ops)
    ax.set_ylabel("Speed (MB/sec — higher is better)")
    ax.set_title("HDFS TestDFSIO Storage Benchmark (6 Files x 32 MB = 192 MB)")
    ax.set_ylim(0, 180)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(loc="upper left", frameon=True)

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 3.0, f"{h:.2f}", ha="center", va="bottom", fontweight="bold", fontsize=9)

    fig.tight_layout()
    fig.savefig(os.path.join(CHART_DIR, "chart5_testdfsio.png"))
    plt.close(fig)


if __name__ == "__main__":
    make_diag1_ecosystem()
    make_diag2_hdfs()
    make_diag3_mapreduce()
    make_diag4_docker_cluster()
    make_upgraded_benchmark_charts()
    print("Generated 4 architecture diagrams and 2 upgraded benchmark charts successfully.")
