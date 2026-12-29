# 02. Solo 4-Day Execution Workflow & Screenshot Checklist

> **Deadline:** Submit PDF Report (25–30 pages, English) + Present (~20 slides, max 20 min) on **Thursday**.

---

## Day-by-Day Roadmap

### Day 1 — Sunday (Today): Environment & All 3 Experiments (~2–3 hours)
- [ ] Install **Docker Desktop (Windows AMD64)** with WSL 2 enabled → restart PC → verify `Engine running`.
- [ ] Run `docker compose up -d --build` in project root.
- [ ] Verify HDFS UI (`http://localhost:9870`) shows **3 Live Nodes** and YARN UI (`http://localhost:8088`) shows **3 Active Nodes**.
- [ ] Run `python scripts/generate_logs.py --lines 2000000` (~260 MB dataset).
- [ ] Run **Experiment 1** (Web Log Analytics via Hadoop Streaming) → save `results/weblog_output.txt`.
- [ ] Run **Experiment 2** (Fault Tolerance: `docker stop hadoop-worker3` → verify HDFS & job still succeed).
- [ ] Run **Experiment 3** (Parallelism Benchmark: 3 Workers vs. 1 Worker + `TestDFSIO`) → record execution times in seconds.
- [ ] Install `matplotlib` (`pip install matplotlib`) and run `python scripts/plot_results.py --input results/weblog_output.txt --t1 <T1> --t3 <T3>` to generate all 4 PNG charts in `results/charts/`.
- [ ] Capture all 10 required screenshots below!

### Day 2 — Monday: Report Part 1 (~3 hours)
- [ ] Create Word document with Cover Page (Topic Name + all 4 group member names), Table of Contents, List of Figures/Tables.
- [ ] Write **Chapter 1 (Introduction)**, **Chapter 2 (Overview, Architecture & Components)**, and **Chapter 3 (Features, Pros & Cons, Comparison Table)** using `docs/01-theory-overview.md`.
- [ ] Insert architecture diagrams (HDFS, YARN, MapReduce, Docker Cluster).

### Day 3 — Tuesday: Report Part 2 & PDF Export (~3 hours)
- [ ] Write **Chapter 4 (Installation & Configuration)** with XML config snippets and cluster verification screenshots.
- [ ] Write **Chapter 5 (Experimental Demo & Evaluation)** with code snippets, experiment outputs, charts, and speedup analysis.
- [ ] Write **Chapter 6 (Conclusion)** & **References**.
- [ ] Update Table of Contents, verify page count is strictly **25–30 pages**, proofread English, and export final **PDF**.
- [ ] Double-check exact filename requirement on LMS (`Web Security Project - Group <group number>.pdf` — confirm with lecturer!).

### Day 4 — Wednesday: Slides & Rehearsal (~2 hours)
- [ ] Build **20 PowerPoint slides** following `docs/04-slide-outline.md` (reuse diagrams, tables, screenshots, and charts directly from the Report).
- [ ] Record a **2-minute backup demo video** (using Windows Snipping Tool or OBS) showing cluster UIs + running MapReduce job, in case classroom Wi-Fi/laptop fails.
- [ ] Practice speaking once with a stopwatch targeting **15–18 minutes**.

### Day 5 — Thursday: Submission & Presentation
- [ ] Upload PDF to LMS before deadline.
- [ ] Present confidently (with backup video ready on USB/desktop).

---

## Mandatory Screenshot Checklist (Capture on Day 1)

Save screenshots in `results/screenshots/` with clear filenames so inserting them into Word/PowerPoint is effortless:

| # | Filename | What to Capture | Used In |
|---|---|---|---|
| 1 | `01_docker_ps.png` | `docker ps` showing all 4 running containers (`hadoop-master`, `worker1..3`) | Ch. 4 & Slide 12 |
| 2 | `02_hdfs_report.png` | `hdfs dfsadmin -report` showing 3 Live DataNodes & capacity | Ch. 4 |
| 3 | `03_hdfs_webui_nodes.png` | Browser `http://localhost:9870` → Datanodes tab (3 healthy nodes) | Ch. 4 & Slide 12 |
| 4 | `04_yarn_webui_nodes.png` | Browser `http://localhost:8088/cluster/nodes` (3 Active NodeManagers) | Ch. 4 & Slide 12 |
| 5 | `05_hdfs_fsck_blocks.png` | `hdfs fsck /data/web_access.log -files -blocks -locations` showing 64 MB blocks & 3x replicas | Ch. 5.1 |
| 6 | `06_mapreduce_terminal.png` | Terminal running Hadoop Streaming job (`map 100% reduce 100%` + elapsed time) | Ch. 5.2 |
| 7 | `07_yarn_job_finished.png` | Browser `http://localhost:8088` showing `SUCCEEDED` application & duration | Ch. 5.2 & Slide 15 |
| 8 | `08_fault_tolerance_deadnode.png` | `docker stop hadoop-worker3` + HDFS UI / `fsck` showing under-replicated blocks still readable (2/3 replicas) | Ch. 5.3 & Slide 16 |
| 9 | `09_fault_tolerance_job_ok.png` | MapReduce job completing `SUCCEEDED` while `worker3` is stopped | Ch. 5.3 & Slide 16 |
| 10 | `10_benchmark_compare.png` | Terminal timings for 1-Worker vs. 3-Workers + `TestDFSIO` output | Ch. 5.4 & Slide 17 |
