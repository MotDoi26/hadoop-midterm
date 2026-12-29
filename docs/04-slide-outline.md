# 04. Presentation Blueprint (~20 Slides, 15–18 Minutes)

> **Official Requirement:** Maximum **20 minutes**, around **20 slides** (not required to submit).
> **Golden Rule:** Aim for **16–18 minutes** of speaking so you never get cut off and leave 2–4 minutes for Q&A. Keep each slide visual (max 4–5 short bullets + 1 diagram/chart/screenshot).

---

## Slide-by-Slide Plan

| Slide | Title | Visual / Asset | Target Time |
|---|---|---|---|
| **1** | **Title Slide** — Apache Hadoop Parallel Processing Platform (Topic 6, Group & Members) | Clean dark/blue theme + Hadoop logo | 0:30 |
| **2** | **Agenda** — Theory → Cluster Setup → 3 Live Experiments → Conclusion | 4-step icon timeline | 0:30 |
| **3** | **Introduction** — Why Big Data Needs Parallel Processing? | Single-node bottleneck vs. distributed cluster graphic | 0:45 |
| **4** | **Apache Hadoop Overview** — Core Modules & Ecosystem | 4-layer stack (Common, HDFS, YARN, MapReduce) | 0:45 |
| **5** | **HDFS Architecture** — Distributed Fault-Tolerant Storage | HDFS Master–Slave + Block Replication diagram | 1:15 |
| **6** | **YARN Architecture** — Cluster Resource Negotiation | YARN RM / NM / AM / Container diagram | 1:00 |
| **7** | **MapReduce Model** — Parallel Processing Pipeline | InputSplit → Map → Combiner → Shuffle → Reduce diagram | 1:15 |
| **8** | **Key Features** — Scalability, Fault Tolerance, Data Locality | 4 clean feature cards | 0:45 |
| **9** | **Pros, Cons & Platform Comparison** | Compact table: Hadoop vs. RDBMS vs. Spark | 1:00 |
| **10** | **Multi-Node Cluster Design** — 1 Master + 3 Workers on Docker | Docker 4-node topology diagram + specs | 1:00 |
| **11** | **Core Configuration** — `core-site`, `hdfs-site`, `yarn-site`, `mapred-site` | Key parameters highlighted (`replication=3`, `blocksize=64MB`) | 0:45 |
| **12** | **Deployment Verification** — Live Cluster Health | Side-by-side screenshots: HDFS UI (`:9870`) & YARN UI (`:8088`) | 0:45 |
| **13** | **Experimental Setup** — Large-Scale Web Access Log Analytics (~260 MB) | Sample log line + `hdfs fsck` block distribution screenshot | 0:45 |
| **14** | **Experiment 1: MapReduce Pipeline** — Python Hadoop Streaming | Short code logic snippet (`mapper.py` → `reducer.py` + Combiner) | 1:00 |
| **15** | **Experiment 1: Analytical Results** — Anomaly Detection & Traffic Trends | `chart1_top_ips.png` + `chart2_status_codes.png` + `chart3_hourly_traffic.png` | 1:15 |
| **16** | **Experiment 2: Fault Tolerance Test** — Live Worker Failure (`worker3` Down) | Before/After screenshots (`docker stop` + job still `SUCCEEDED`) | 1:00 |
| **17** | **Experiment 3: Parallelism Benchmark** — 1 Worker vs. 3 Workers | `chart4_benchmark.png` + `TestDFSIO` summary table | 1:00 |
| **18** | **Live Demo / Backup Video** | Live terminal/UI walkthrough OR 2-min recorded backup video | 2:00 |
| **19** | **Conclusion & Future Work** | 3 key takeaways + Spark/Hive extension | 0:45 |
| **20** | **Thank You & Q&A** | GitHub repo link / QR code | — |

**Total Speaking Time:** ~**17 minutes 45 seconds** (fits comfortably inside the 20-minute cap!).

---

## Likely Q&A Questions from Lecturer & Ready Answers

1. **Q: Why did you set `dfs.blocksize = 64 MB` instead of the default `128 MB`?**
   - *A:* Our experimental web log dataset is ~260 MB. Using 64 MB blocks produces 4–5 HDFS blocks (InputSplits) distributed across all 3 DataNodes, allowing us to clearly demonstrate parallel Map execution and multi-node block replication without requiring multi-gigabyte disk space on a single laptop.
2. **Q: Why is the speedup with 3 Workers less than a perfect 3.0x compared to 1 Worker?**
   - *A:* Due to Amdahl's Law and fixed distributed overhead: YARN ApplicationMaster startup, container allocation, network Shuffle & Sort phase, and shared physical CPU/disk I/O on a single host running Docker containers.
3. **Q: What happens if the NameNode itself crashes?**
   - *A:* In a standard single-NameNode setup, the NameNode is a Single Point of Failure (SPOF). In production Hadoop 3.x, this is solved by **HDFS High Availability (HA)** using an Active NameNode, a Standby NameNode, Quorum Journal Managers (QJM), and Apache ZooKeeper for automatic failover.
4. **Q: Why use Hadoop MapReduce today when Apache Spark is faster?**
   - *A:* Spark excels at in-memory iterative workloads (ML, interactive queries) but requires significantly more RAM. Hadoop's HDFS and YARN remain foundational storage/resource layers (Spark often runs *on top* of HDFS + YARN), and MapReduce remains cost-effective for massive disk-bound batch ETL on RAM-constrained commodity clusters.
