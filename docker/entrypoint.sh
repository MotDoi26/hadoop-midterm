#!/usr/bin/env bash
set -euo pipefail

ROLE="${HADOOP_ROLE:-master}"
export HADOOP_HOME=/opt/hadoop
export PATH="$HADOOP_HOME/bin:$HADOOP_HOME/sbin:$PATH"

mkdir -p /hadoop/dfs/name /hadoop/dfs/data /hadoop/tmp /opt/hadoop/logs
chown -R hadoop:hadoop /hadoop /opt/hadoop/logs

if [ "$ROLE" = "master" ]; then
  if [ ! -d "/hadoop/dfs/name/current" ]; then
    echo "[master] Formatting HDFS NameNode..."
    su -s /bin/bash hadoop -c "$HADOOP_HOME/bin/hdfs namenode -format -nonInteractive -force -clusterId hadoop-midterm-cluster"
  fi

  echo "[master] Starting HDFS NameNode..."
  su -s /bin/bash hadoop -c "$HADOOP_HOME/bin/hdfs --daemon start namenode"

  echo "[master] Starting YARN ResourceManager..."
  su -s /bin/bash hadoop -c "$HADOOP_HOME/bin/yarn --daemon start resourcemanager"

  echo "[master] Starting MapReduce JobHistoryServer..."
  su -s /bin/bash hadoop -c "$HADOOP_HOME/bin/mapred --daemon start historyserver"

  echo "[master] All master daemons started."
  tail -F /opt/hadoop/logs/*.log
elif [ "$ROLE" = "worker" ]; then
  echo "[worker] Waiting for NameNode (hadoop-master:9000)..."
  until bash -c "</dev/tcp/hadoop-master/9000" 2>/dev/null; do
    sleep 2
  done

  echo "[worker] Starting HDFS DataNode..."
  su -s /bin/bash hadoop -c "$HADOOP_HOME/bin/hdfs --daemon start datanode"

  echo "[worker] Starting YARN NodeManager..."
  su -s /bin/bash hadoop -c "$HADOOP_HOME/bin/yarn --daemon start nodemanager"

  echo "[worker] All worker daemons started."
  tail -F /opt/hadoop/logs/*.log
else
  echo "Unknown HADOOP_ROLE: $ROLE"
  exit 1
fi
