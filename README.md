# Apache Hadoop Parallel Processing Platform — Midterm Project

> **Topic 6:** Study the Apache Hadoop parallel processing platform: overview, architecture, components, functionality. Install and experiment Apache Hadoop.
>
> **Project Title:** *Apache Hadoop Parallel Processing Platform: Architecture Analysis, Multi-Node Deployment, and Experimental Evaluation on Large-Scale Web Log Analytics*

## Cluster Architecture

This project deploys a **4-node Multi-Node Apache Hadoop 3.4.1 cluster** using Docker Compose (1 Master + 3 Workers) to preserve **Data Locality** (co-locating HDFS DataNodes and YARN NodeManagers on each worker node).

```mermaid
flowchart TB
    subgraph Master["hadoop-master (Master Node)"]
        NN["HDFS NameNode<br/>Web UI :9870 | RPC :9000"]
        RM["YARN ResourceManager<br/>Web UI :8088"]
        JHS["MapReduce JobHistoryServer<br/>Web UI :19888"]
    end

    subgraph W1["hadoop-worker1"]
        DN1["DataNode :9864"]
        NM1["NodeManager :8042"]
    end

    subgraph W2["hadoop-worker2"]
        DN2["DataNode :9865"]
        NM2["NodeManager :8043"]
    end

    subgraph W3["hadoop-worker3"]
        DN3["DataNode :9866"]
        NM3["NodeManager :8044"]
    end

    NN <-->|Heartbeats & Block Reports| DN1
    NN <-->|Heartbeats & Block Reports| DN2
    NN <-->|Heartbeats & Block Reports| DN3

    RM <-->|Resource Scheduling| NM1
    RM <-->|Resource Scheduling| NM2
    RM <-->|Resource Scheduling| NM3
```

## Repository Structure

```text
hadoop-midterm/
├── README.md                     # Project overview & quick start
├── docker-compose.yml            # 1 Master + 3 Workers multi-node cluster
├── docker/
│   ├── Dockerfile                # Official apache/hadoop:3.4.1 + Python 3 + configs
│   └── entrypoint.sh             # Master / Worker daemon launcher
├── config/
│   ├── core-site.xml             # HDFS defaultFS & I/O buffer tuning
│   ├── hdfs-site.xml             # Replication=3, BlockSize=64MB, storage dirs
│   ├── yarn-site.xml             # ResourceManager, shuffle service, NodeManager limits
│   └── mapred-site.xml           # MapReduce-on-YARN & JobHistoryServer config
├── scripts/
│   ├── generate_logs.py          # Synthetic Apache Web Access Log generator (~260 MB)
│   ├── mapper.py                 # Hadoop Streaming Mapper (IP, Status, Hour, Endpoint, Bytes)
│   ├── reducer.py                # Hadoop Streaming Combiner & Reducer
│   └── plot_results.py           # Result summary & PNG chart generator
└── docs/
    ├── 01-theory-overview.md     # Complete theory (Overview, HDFS, YARN, MapReduce, Pros/Cons, Comparison)
    ├── 02-workflow-roadmap.md    # 4-day execution roadmap & screenshot checklist
    ├── 03-report-outline.md      # 25-30 page English report blueprint
    ├── 04-slide-outline.md       # 20-slide presentation outline & Q&A prep
    └── 05-demo-guide.md          # Step-by-step commands for all 3 experiments
```

## Quick Start

1. **Start the 4-node Hadoop cluster** (requires Docker Desktop running):
   ```powershell
   docker compose up -d --build
   ```
2. **Verify Web UIs in browser:**
   - HDFS NameNode UI: `http://localhost:9870`
   - YARN ResourceManager UI: `http://localhost:8088`
   - MapReduce JobHistory UI: `http://localhost:19888`
3. **Generate synthetic web logs (~260 MB):**
   ```powershell
   python scripts/generate_logs.py --lines 2000000
   ```
4. **Follow [docs/05-demo-guide.md](docs/05-demo-guide.md)** to run all 3 experiments:
   - **Experiment 1:** Large-Scale Web Log Analytics via Hadoop Streaming (Python)
   - **Experiment 2:** HDFS Fault Tolerance Verification (live worker node failure)
   - **Experiment 3:** Parallel Performance Benchmark (1 Worker vs. 3 Workers & `TestDFSIO`)
