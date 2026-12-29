#!/usr/bin/env bash
set -euo pipefail

echo "=== [1/3] SEQUENTIAL BASELINE (1 Map Slot, 1 Reduce) ==="
T1_START=$(date +%s)
bash /workspace/scripts/run_weblog_job.sh WebLog_Analytics_1Slot_Seq 1 /output/weblog_1slot 1
T1_END=$(date +%s)
echo "BENCH_T1_WALL_SEC=$((T1_END - T1_START))"

echo "=== [2/3] PARALLEL 3-WORKER RUN (4 Maps Parallel, 3 Reduces) ==="
T3_START=$(date +%s)
bash /workspace/scripts/run_weblog_job.sh WebLog_Analytics_3Workers_Bench 3 /output/weblog_3bench 0
T3_END=$(date +%s)
echo "BENCH_T3_WALL_SEC=$((T3_END - T3_START))"

echo "=== [3/3] BUILT-IN TestDFSIO BENCHMARK (6 files x 32 MB = 192 MB) ==="
TEST_JAR=$(ls /opt/hadoop/share/hadoop/mapreduce/hadoop-mapreduce-client-jobclient-*-tests.jar | head -n 1)
hadoop jar "$TEST_JAR" TestDFSIO -clean >/dev/null 2>&1 || true
hadoop jar "$TEST_JAR" TestDFSIO -write -nrFiles 6 -size 32MB
hadoop jar "$TEST_JAR" TestDFSIO -read  -nrFiles 6 -size 32MB
hadoop jar "$TEST_JAR" TestDFSIO -clean >/dev/null 2>&1 || true
echo "=== BENCHMARK COMPLETE ==="
