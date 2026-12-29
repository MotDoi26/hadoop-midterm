# 05. Step-by-Step Demo & Experiment Guide

Run all commands below in **PowerShell** from the project root directory (`hadoop-midterm`).

---

## Step 0: Start & Verify the Multi-Node Cluster

```powershell
# Build image and start 1 Master + 3 Workers
docker compose up -d --build

# Wait ~20-30 seconds for daemons to initialize, then check running containers
docker ps
# [SCREENSHOT 01_docker_ps.png]
```

Verify HDFS & YARN cluster health:

```powershell
# Check 3 Live DataNodes in HDFS
docker exec -it hadoop-master hdfs dfsadmin -report
# [SCREENSHOT 02_hdfs_report.png]

# Check 3 Active NodeManagers in YARN
docker exec -it hadoop-master yarn node -list
```

Open Web UIs in Chrome/Edge and capture screenshots:
- **HDFS NameNode UI:** `http://localhost:9870` → click **Datanodes** (`[SCREENSHOT 03_hdfs_webui_nodes.png]`)
- **YARN ResourceManager UI:** `http://localhost:8088/cluster/nodes` (`[SCREENSHOT 04_yarn_webui_nodes.png]`)
- **MapReduce JobHistory UI:** `http://localhost:19888`

---

## Step 1: Generate Dataset (~260 MB) & Upload to HDFS

```powershell
# Generate 2,000,000 synthetic Apache web access log lines (~260 MB)
python scripts/generate_logs.py --lines 2000000

# Create HDFS input directory and upload the log file
docker exec -it hadoop-master hdfs dfs -mkdir -p /data
docker exec -it hadoop-master hdfs dfs -put -f /workspace/data/web_access.log /data/

# Inspect 64 MB blocks and 3x replication across worker1, worker2, worker3
docker exec -it hadoop-master hdfs fsck /data/web_access.log -files -blocks -locations
# [SCREENSHOT 05_hdfs_fsck_blocks.png]
```

---

## Step 2: Experiment 1 — Large-Scale Web Log Analytics (3 Workers)

Run the Python Hadoop Streaming MapReduce job with **Combiner** enabled and measure total execution time (`T3`):

```powershell
Measure-Command {
  docker exec hadoop-master bash -c '
    STREAMING_JAR=$(ls /opt/hadoop/share/hadoop/tools/lib/hadoop-streaming-*.jar | head -n 1)
    hdfs dfs -rm -r -f /output/weblog_3nodes
    hadoop jar "$STREAMING_JAR" \
      -D mapreduce.job.name="WebLog_Analytics_3Workers" \
      -D mapreduce.job.reduces=3 \
      -files /workspace/scripts/mapper.py,/workspace/scripts/reducer.py \
      -mapper "python mapper.py" \
      -combiner "python reducer.py" \
      -reducer "python reducer.py" \
      -input /data/web_access.log \
      -output /output/weblog_3nodes
  '
}
# Record TotalSeconds as T3!
# [SCREENSHOT 06_mapreduce_terminal.png]
# Open http://localhost:8088 -> capture completed job [SCREENSHOT 07_yarn_job_finished.png]
```

Export results from HDFS to host and inspect top findings:

```powershell
docker exec hadoop-master bash -c "hdfs dfs -cat /output/weblog_3nodes/part-* > /workspace/results/weblog_output.txt"
python scripts/plot_results.py --input results/weblog_output.txt
```

---

## Step 3: Experiment 2 — HDFS Fault Tolerance Demo

Simulate a sudden hardware failure by stopping **`hadoop-worker3`**:

```powershell
# 1. Kill worker3 (takes down both DataNode #3 and NodeManager #3)
docker stop hadoop-worker3

# 2. Check HDFS health (wait ~10-15s or inspect fsck)
docker exec -it hadoop-master hdfs fsck /data/web_access.log -files -blocks -locations
# Notice blocks still have 2 healthy replicas on worker1 and worker2 -> ZERO data loss!
# [SCREENSHOT 08_fault_tolerance_deadnode.png]

# 3. Verify file readability directly from remaining replicas
docker exec -it hadoop-master bash -c "hdfs dfs -cat /data/web_access.log | head -n 5"

# 4. Run the MapReduce job while worker3 is DEAD to prove uninterrupted parallel computation
docker exec hadoop-master bash -c '
  STREAMING_JAR=$(ls /opt/hadoop/share/hadoop/tools/lib/hadoop-streaming-*.jar | head -n 1)
  hdfs dfs -rm -r -f /output/weblog_fault_test
  hadoop jar "$STREAMING_JAR" \
    -D mapreduce.job.name="WebLog_FaultTolerance_Test" \
    -D mapreduce.job.reduces=2 \
    -files /workspace/scripts/mapper.py,/workspace/scripts/reducer.py \
    -mapper "python mapper.py" \
    -combiner "python reducer.py" \
    -reducer "python reducer.py" \
    -input /data/web_access.log \
    -output /output/weblog_fault_test
'
# [SCREENSHOT 09_fault_tolerance_job_ok.png]

# 5. Bring worker3 back online
docker start hadoop-worker3
```

---

## Step 4: Experiment 3 — Parallelism Benchmark (1 Worker vs. 3 Workers)

Compare **3 Workers** (`T3` already recorded in Step 2) against **1 Worker** (`T1`):

```powershell
# Stop worker2 and worker3 so only 1 Worker (1 DN + 1 NM) processes the dataset
docker stop hadoop-worker2 hadoop-worker3

# Wait ~10s, then time the exact same MapReduce job on 1 Worker
Measure-Command {
  docker exec hadoop-master bash -c '
    STREAMING_JAR=$(ls /opt/hadoop/share/hadoop/tools/lib/hadoop-streaming-*.jar | head -n 1)
    hdfs dfs -rm -r -f /output/weblog_1node
    hadoop jar "$STREAMING_JAR" \
      -D mapreduce.job.name="WebLog_Analytics_1Worker" \
      -D mapreduce.job.reduces=1 \
      -files /workspace/scripts/mapper.py,/workspace/scripts/reducer.py \
      -mapper "python mapper.py" \
      -combiner "python reducer.py" \
      -reducer "python reducer.py" \
      -input /data/web_access.log \
      -output /output/weblog_1node
  '
}
# Record TotalSeconds as T1!

# Restore all 3 Workers
docker start hadoop-worker2 hadoop-worker3
```

### Optional Bonus Benchmark: Built-in `TestDFSIO` (HDFS I/O Throughput)

```powershell
# Write test (6 files x 32 MB = 192 MB)
docker exec -it hadoop-master bash -c '
  TEST_JAR=$(ls /opt/hadoop/share/hadoop/mapreduce/hadoop-mapreduce-client-jobclient-*-tests.jar | head -n 1)
  hadoop jar "$TEST_JAR" TestDFSIO -write -nrFiles 6 -size 32MB
  hadoop jar "$TEST_JAR" TestDFSIO -read  -nrFiles 6 -size 32MB
  hadoop jar "$TEST_JAR" TestDFSIO -clean
'
# [SCREENSHOT 10_benchmark_compare.png]
```

---

## Step 5: Generate Publication-Ready Charts for Report & Slides

```powershell
pip install matplotlib
python scripts/plot_results.py --input results/weblog_output.txt --t1 <REPLACE_WITH_T1> --t3 <REPLACE_WITH_T3>
```

All 4 charts will be saved in `results/charts/`:
1. `chart1_top_ips.png`
2. `chart2_status_codes.png`
3. `chart3_hourly_traffic.png`
4. `chart4_benchmark.png`

---

## Cleanup (After Finishing Presentation)

```powershell
docker compose down -v
```
