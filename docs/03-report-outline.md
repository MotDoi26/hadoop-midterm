# 03. Report Blueprint (25–30 Pages, English, PDF)

> **Official Assignment Requirements:**
> - Written in **English**, approximately **25–30 pages**, submitted as **PDF**.
> - Must include a **Cover Page** (topic title + names of all group members).
> - Mandatory sections: **Introduction**, **Content (Architecture / Features / Pros & Cons / Installation / Configuration / Demo)**, **Conclusion**, **References**.
> - Verify exact LMS filename format (`Web Security Project - Group <group number>.pdf` vs. course name).

---

## Recommended Formatting (Word / Google Docs)
- **Font:** Times New Roman or Calibri, **11–12 pt**, Line Spacing **1.15–1.5**, Margins **1 inch (2.54 cm)**.
- **Code Blocks:** Consolas / Courier New **9.5 pt** inside light-gray shaded boxes.
- **Captions:** Number every Figure (`Figure 2.1: HDFS Architecture`) and Table (`Table 3.1: Platform Comparison`) to auto-generate Lists of Figures/Tables.

---

## Detailed Page Budget (Target: ~27–28 Pages)

### Front Matter (3 Pages)
- **Page 1 — Cover Page:** University/Faculty header, Course Name, Project Title, Topic 6 statement, Group Number, Full Names & Student IDs of all 4 members, Lecturer Name, Date.
- **Page 2 — Table of Contents** (auto-generated).
- **Page 3 — List of Figures & List of Tables** (auto-generated).

### Chapter 1: Introduction (2 Pages)
- **1.1 Background & Motivation:** Growth of Big Data (Volume, Velocity, Variety) and why single-machine processing fails.
- **1.2 Problem Statement:** Analyzing hundreds of megabytes to terabytes of web server logs efficiently while tolerating hardware failures.
- **1.3 Objectives & Scope:** Studying Hadoop's architecture, deploying a reproducible 4-node Docker cluster, and conducting 3 quantitative experiments.
- **1.4 Report Organization:** Brief paragraph summarizing Chapters 2–6.

### Chapter 2: Apache Hadoop Overview, Architecture & Core Components (6–7 Pages)
- **2.1 Platform Overview & Hadoop Ecosystem** (~1 page) — History (GFS/MapReduce), 4 core modules, ecosystem map.
- **2.2 HDFS Architecture** (~2 pages) — NameNode, DataNode, Secondary NameNode, Blocks, Replication, Rack Awareness, Read/Write workflows + *Figure 2.1 (HDFS Diagram)*.
- **2.3 YARN Architecture** (~1.5 pages) — ResourceManager, NodeManager, ApplicationMaster, Containers, Schedulers + *Figure 2.2 (YARN Sequence Diagram)*.
- **2.4 MapReduce Parallel Processing Model** (~2 pages) — InputSplits, Map, Combiner, Shuffle & Sort, Reduce, Hadoop Streaming + *Figure 2.3 (MapReduce Flow)*.

### Chapter 3: Key Features, Pros and Cons (3–4 Pages)
- **3.1 Core Features & Functionality** (~1.5 pages) — Scalability, Fault Tolerance, Data Locality, Schema-on-Read, High Throughput.
- **3.2 Advantages and Limitations** (~1 page) — Structured analysis including Small Files problem & Disk I/O latency.
- **3.3 Comparative Analysis** (~1 page) — *Table 3.1: Apache Hadoop vs. Traditional RDBMS vs. Apache Spark* + discussion of when to choose Hadoop.

### Chapter 4: Multi-Node Installation and Configuration (5–6 Pages)
- **4.1 Experimental Environment & Cluster Topology** (~1 page) — Host hardware specs (Windows AMD64, 12 vCores, 16 GB RAM, Docker Desktop), 1 Master + 3 Workers topology + *Figure 4.1 (Docker Cluster Diagram)* + *Table 4.1 (Node Port & Role Mapping)*.
- **4.2 Containerization & Core XML Configuration** (~2.5 pages) — Explain `Dockerfile`, `docker-compose.yml`, `core-site.xml`, `hdfs-site.xml` (why `dfs.replication=3` and `dfs.blocksize=64MB`), `yarn-site.xml`, and `mapred-site.xml`.
- **4.3 Deployment Steps & Cluster Verification** (~2 pages) — Step-by-step commands + *Figures 4.2–4.5* (`docker ps`, `hdfs dfsadmin -report`, HDFS Web UI `:9870`, YARN Web UI `:8088`).

### Chapter 5: Experimental Demo and Performance Evaluation (6–7 Pages)
- **5.1 Dataset Design & HDFS Ingestion** (~1 page) — Synthetic Apache Combined Log dataset (2,000,000 lines, ~260 MB, injected anomalous IPs) + `hdfs fsck` block distribution screenshot.
- **5.2 Experiment 1: Large-Scale Web Log Analytics (MapReduce)** (~2.5 pages) — Python `mapper.py` & `reducer.py` code listings, Hadoop Streaming command with `-combiner`, job execution screenshots + *Charts 1–3* (Top IPs highlighting anomalous traffic, HTTP Status distribution, 24-hour traffic curve).
- **5.3 Experiment 2: HDFS Fault Tolerance Evaluation** (~1.5 pages) — Stopping `hadoop-worker3` live, inspecting under-replicated blocks (2/3 replicas), verifying uninterrupted data readability and MapReduce job completion + screenshots.
- **5.4 Experiment 3: Parallel Performance Benchmark** (~1.5 pages) — Timing comparison between **1 Worker vs. 3 Workers** + `TestDFSIO` read/write throughput + *Table 5.1* + *Chart 4 (Speedup Bar Chart)* + discussion of container/shuffle overhead vs. theoretical linear speedup.

### Chapter 6: Conclusion and Future Work (1.5 Pages)
- **6.1 Summary of Findings:** Key architectural takeaways and quantitative experimental results.
- **6.2 Limitations & Future Directions:** Deploying across physical/cloud VMs, enabling NameNode High Availability (ZooKeeper), integrating Apache Hive/Spark for SQL and real-time analytics.

### References (1 Page)
- 6–10 properly formatted academic papers, textbooks, and official Apache Hadoop 3.4.1 documentation URLs.
