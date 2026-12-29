#!/usr/bin/env bash
set -euo pipefail

JOB_NAME="${1:-WebLog_Analytics_3Workers}"
NUM_REDUCES="${2:-3}"
OUTPUT_DIR="${3:-/output/weblog_3nodes}"
MAP_LIMIT="${4:-0}"

STREAMING_JAR=$(ls /opt/hadoop/share/hadoop/tools/lib/hadoop-streaming-*.jar | head -n 1)

hdfs dfs -rm -r -f "$OUTPUT_DIR" >/dev/null 2>&1 || true

EXTRA_OPTS=()
if [ "$MAP_LIMIT" != "0" ]; then
  EXTRA_OPTS+=(-D "mapreduce.job.running.map.limit=$MAP_LIMIT")
fi

hadoop jar "$STREAMING_JAR" \
  -D mapreduce.job.name="$JOB_NAME" \
  -D mapreduce.job.reduces="$NUM_REDUCES" \
  ${EXTRA_OPTS[@]+"${EXTRA_OPTS[@]}"} \
  -files /workspace/scripts/mapper.py,/workspace/scripts/reducer.py \
  -mapper "python mapper.py" \
  -combiner "python reducer.py" \
  -reducer "python reducer.py" \
  -input /data/web_access.log \
  -output "$OUTPUT_DIR"
