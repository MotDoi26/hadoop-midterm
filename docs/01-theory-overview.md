# 01. Apache Hadoop Theory Reference (Report Chapters 1–3)

This document consolidates the core English academic content for **Introduction**, **Overview & Architecture**, **Core Components**, **Features**, **Pros & Cons**, **Comparisons**, and **References**.

---

## 1. Overview & Background

**Apache Hadoop** is an open-source distributed storage and parallel processing framework designed to store and analyze massive datasets across clusters of commodity hardware. Inspired by Google's foundational papers on the **Google File System (GFS, 2003)** and **MapReduce (2004)**, Hadoop was created by Doug Cutting and Mike Cafarella in 2006 and is maintained by the Apache Software Foundation.

### Core Design Philosophy
- **Move Computation to Data (Data Locality):** Rather than moving gigabytes or terabytes of data across the network to compute servers, Hadoop dispatches processing tasks to the nodes where data blocks already reside.
- **Scale-Out on Commodity Hardware:** Capacity grows horizontally by adding inexpensive servers instead of scaling vertically with specialized mainframes.
- **Assume Hardware Failure is Normal:** Fault tolerance is built into software via automatic data replication and task re-execution.

### The Four Core Modules of Apache Hadoop
1. **Hadoop Common:** Shared Java libraries, utilities, RPC layer, and filesystem abstractions required by all other modules.
2. **HDFS (Hadoop Distributed File System):** High-throughput, fault-tolerant distributed storage layer.
3. **YARN (Yet Another Resource Negotiator):** Cluster resource management and job scheduling layer (introduced in Hadoop 2.0).
4. **Hadoop MapReduce:** Distributed parallel batch-processing programming model built on top of YARN.

---

## 2. HDFS Architecture & Mechanics

HDFS follows a **Master–Worker** architecture optimized for **Write-Once, Read-Many (WORM)** streaming access over large files.

```mermaid
flowchart LR
    Client["HDFS Client"]
    NN["NameNode<br/>(Metadata: Namespace, Block Map)"]
    SNN["Secondary NameNode /<br/>Standby NameNode"]
    DN1["DataNode 1<br/>Blocks: B1, B2"]
    DN2["DataNode 2<br/>Blocks: B1, B3"]
    DN3["DataNode 3<br/>Blocks: B2, B3"]

    Client -->|1. Metadata Ops: open/create| NN
    NN -->|2. Block Locations| Client
    Client -->|3. Direct Block Read/Write Pipeline| DN1
    DN1 -->|Replicate| DN2
    DN2 -->|Replicate| DN3
    DN1 -.->|Heartbeat + BlockReport| NN
    DN2 -.->|Heartbeat + BlockReport| NN
    DN3 -.->|Heartbeat + BlockReport| NN
    SNN -.->|Checkpoint fsimage + edits| NN
```

### Key HDFS Components
- **NameNode (Master):** Manages the filesystem namespace (directory tree, permissions, file-to-block mappings) in RAM using `FsImage` (persistent snapshot) and `EditLog` (transaction journal). Never stores actual user data blocks.
- **DataNodes (Workers):** Store and retrieve fixed-size **Blocks** (default **128 MB** in production; **64 MB** in our experimental cluster) on local disks. Send periodic **Heartbeats** (every 3s) and **Block Reports** to the NameNode.
- **Replication & Rack Awareness:** Each block is replicated across multiple DataNodes (default replication factor = **3**: 1st replica local, 2nd on a different rack, 3rd on another node in the second rack). If a DataNode misses heartbeats (default timeout ~10 min, configurable), the NameNode marks it dead and schedules re-replication of under-replicated blocks.

### File Write vs. File Read Anatomy
- **Write Pipeline:** Client asks NameNode to create a file → NameNode checks permissions & returns a list of 3 DataNodes → Client streams 64 KB packets to DataNode 1, which pipelines to DataNode 2, then DataNode 3 → Acknowledgments flow backward before the NameNode commits block completion.
- **Read Flow:** Client requests block locations from NameNode → NameNode returns sorted list of closest DataNodes → Client reads blocks directly from the nearest healthy DataNode in parallel/sequence; if a DataNode fails mid-read, the client transparently switches to another replica.

---

## 3. YARN Architecture & Resource Management

YARN decouples resource management from the MapReduce processing engine, allowing Hadoop clusters to run multiple workloads (MapReduce, Apache Spark, Tez, Flink) simultaneously.

```mermaid
sequenceDiagram
    participant Client
    participant RM as ResourceManager (Master)
    participant NM as NodeManager (Worker)
    participant AM as ApplicationMaster

    Client->>RM: 1. Submit Application
    RM->>NM: 2. Allocate initial Container & launch AM
    NM->>AM: 3. Start ApplicationMaster
    AM->>RM: 4. Request Resource Containers (RAM, vCores)
    RM-->>AM: 5. Grant Container Leases
    AM->>NM: 6. Launch Map/Reduce Tasks in Containers
    NM-->>AM: 7. Task Progress & Status
    AM-->>Client: 8. Final Job Completion & Metrics
```

### Core YARN Components
- **ResourceManager (RM):** Global cluster authority consisting of two components:
  - *Scheduler:* Allocates resources (`FIFO`, `Capacity Scheduler`, or `Fair Scheduler`) without tracking application internals.
  - *ApplicationsManager:* Accepts job submissions, negotiates the first container for each `ApplicationMaster`, and restarts it on failure.
- **NodeManager (NM):** Per-worker agent managing CPU/memory **Containers**, monitoring container resource usage, and reporting node health to the RM.
- **ApplicationMaster (AM):** Per-application coordinator that negotiates containers from the RM and monitors task execution and fault recovery for its specific job.

---

## 4. MapReduce Parallel Execution Model

MapReduce processes massive datasets as `<Key, Value>` pairs across five structured stages:

```mermaid
flowchart LR
    HDFS["HDFS Input File<br/>(4 x 64MB Blocks)"] --> Split["InputSplits"]
    Split --> M1["Mapper 1"]
    Split --> M2["Mapper 2"]
    Split --> M3["Mapper 3"]
    M1 --> C1["Combiner 1"]
    M2 --> C2["Combiner 2"]
    M3 --> C3["Combiner 3"]
    C1 --> Shuf["Shuffle & Sort<br/>(Partition by Key Hash)"]
    C2 --> Shuf
    C3 --> Shuf
    Shuf --> R1["Reducer 1"]
    Shuf --> R2["Reducer 2"]
    R1 --> Out["HDFS Output<br/>(part-00000, part-00001)"]
    R2 --> Out
```

1. **InputSplit:** Logical division of input data (typically 1 split per HDFS block); each split spawns one Map task.
2. **Map Phase:** Transforms raw records into intermediate `<Key, Value>` pairs (e.g., `IP:185.220.101.42 -> 1`).
3. **Combiner Phase (Optional Local Aggregation):** Runs a mini-reducer locally on each Mapper's output to drastically reduce network I/O during shuffle.
4. **Shuffle & Sort:** Framework partitions keys by hash, transfers intermediate pairs across the network to Reducers, and merge-sorts them by key.
5. **Reduce Phase:** Aggregates all values associated with each unique key and writes final results back to HDFS.

> **Hadoop Streaming:** A built-in utility (`hadoop-streaming-*.jar`) enabling developers to write Mapper and Reducer programs in any language that reads `stdin` and writes `stdout` (such as Python 3), while retaining full YARN scheduling and HDFS parallelism.

---

## 5. Key Features, Pros & Cons

### Key Features
- **Horizontal Scalability:** Linearly scales from a few nodes to thousands of servers and petabytes of data.
- **High Fault Tolerance:** Block replication (HDFS) + speculative execution & automatic task retry (YARN/MapReduce).
- **Data Locality Optimization:** Minimizes network congestion by running Map tasks on nodes hosting the target blocks.
- **Schema-on-Read Flexibility:** Stores structured (CSV/Parquet), semi-structured (JSON/Web Logs), and unstructured data (images, text) without upfront schema enforcement.
- **Open-Source Ecosystem:** Integrates seamlessly with Hive, HBase, Pig, Sqoop, Flume, Spark, and Kafka.

### Advantages vs. Limitations

| Advantages (Pros) | Limitations (Cons) |
|---|---|
| Cost-effective storage & compute on commodity servers | **High Disk I/O Overhead:** MapReduce persists intermediate states to disk, making it slow for iterative ML/graph algorithms |
| Proven reliability for petabyte-scale batch ETL & log analytics | **Batch-Only Latency:** Not suitable for real-time low-latency (<1s) stream processing or OLTP queries |
| Resilient to hardware crashes via 3x replication | **Small Files Problem:** Millions of tiny files exhaust NameNode RAM because every file/block consumes ~150 bytes of metadata |
| Language flexibility via Hadoop Streaming (Java, Python, C++) | **Operational Complexity:** Multi-node tuning, security (Kerberos), and cluster administration require expertise |

---

## 6. Comparison: Apache Hadoop vs. Traditional RDBMS vs. Apache Spark

| Criterion | Apache Hadoop (HDFS + MapReduce) | Traditional RDBMS (MySQL / PostgreSQL) | Apache Spark (on HDFS / YARN) |
|---|---|---|---|
| **Primary Data Scale** | Terabytes to Petabytes | Gigabytes to Low Terabytes | Terabytes to Petabytes |
| **Data Structure** | Structured, Semi-structured, Unstructured | Strictly Structured (Schema-on-Write) | Structured, Semi-structured, Unstructured |
| **Processing Engine** | Disk-based Batch MapReduce | ACID Row/Column SQL Engine | In-Memory DAG Execution |
| **Relative Speed** | High throughput for batch; slower for iterative jobs | Fast for indexed OLTP point queries | 10x–100x faster than MapReduce for in-memory/iterative workloads |
| **Scalability** | Horizontal (Scale-Out) | Primarily Vertical (Scale-Up) | Horizontal (Scale-Out) |
| **Hardware Cost** | Low (Commodity clusters) | Medium–High (Enterprise servers) | Medium (Higher RAM requirements) |
| **Best Use Cases** | Archival data lakes, batch log analytics, ETL | Banking transactions, ERP, web app OLTP | Real-time streaming, ML pipelines, interactive analytics |

---

## 7. Key Academic References (APA / IEEE Ready)

1. Ghemawat, S., Gobioff, H., & Leung, S. T. (2003). *The Google File System*. Proceedings of the 19th ACM Symposium on Operating Systems Principles (SOSP '03), 29–43.
2. Dean, J., & Ghemawat, S. (2004). *MapReduce: Simplified Data Processing on Large Clusters*. Proceedings of the 6th USENIX OSDI, 137–150.
3. Vavilapalli, V. K., et al. (2013). *Apache Hadoop YARN: Yet Another Resource Negotiator*. Proceedings of the 4th Annual Symposium on Cloud Computing (SOCC '13).
4. White, T. (2015). *Hadoop: The Definitive Guide* (4th ed.). O'Reilly Media.
5. Apache Software Foundation. (2024). *Apache Hadoop 3.4.1 Documentation*. https://hadoop.apache.org/docs/r3.4.1/
