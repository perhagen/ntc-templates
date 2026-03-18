# Features Research — v2.0 FTD Cluster Templates

**Focus:** Per-command field specifications and parsing analysis for 20 FTD commands
**Source:** `/Users/phagen/src/get-asa-stats/ftd_device_responses.yaml`
**Platform:** Cisco Secure Firewall 3140 Threat Defense v7.2.3, 3-node cluster

---

## Command Analysis Summary

| # | Command | Template Name | Cluster | Complexity | Records/Node |
|---|---------|---------------|---------|------------|--------------|
| 1 | show version | cisco_ftd_show_version | per-node only | LOW | 1 |
| 2 | show time | cisco_ftd_show_time | none | LOW | 1 |
| 3 | cluster exec show asp drop | cisco_ftd_show_asp_drop | per-node only | MEDIUM | multi-row |
| 4 | show cluster cpu usage | cisco_ftd_show_cluster_cpu_usage | summary + per-node | LOW | 1 |
| 5 | cluster exec show cpu core | cisco_ftd_show_cpu_core | per-node only | MEDIUM | multi-row |
| 6 | cluster exec show asp inspect-dp snort | cisco_ftd_show_asp_inspect_dp_snort | per-node only | MEDIUM | multi-row |
| 7 | show cluster memory | cisco_ftd_show_cluster_memory | summary + per-node | LOW | 1 |
| 8 | cluster exec show snort statistics | cisco_ftd_show_snort_statistics | per-node only | MEDIUM | 1 |
| 9 | show cluster resource usage | cisco_ftd_show_cluster_resource_usage | summary + per-node | MEDIUM | multi-row |
| 10 | show cluster info packet-distribution | cisco_ftd_show_cluster_info_packet_distribution | tabular | LOW | multi-row |
| 11 | show cluster info load-monitor | cisco_ftd_show_cluster_info_load_monitor | unit mapping + intervals | HIGH | multi-row |
| 12 | show cluster info health | cisco_ftd_show_cluster_info_health | matrix format | HIGH | multi-row |
| 13 | show cluster conn count | cisco_ftd_show_cluster_conn_count | summary + per-node | MEDIUM | 1 |
| 14 | cluster exec show route | cisco_ftd_show_route | per-node only | LOW | multi-row |
| 15 | cluster exec show snort tls-offload tracker | cisco_ftd_show_snort_tls_offload_tracker | per-node only | LOW | 1 |
| 16 | cluster exec show crypto accelerator statistics | cisco_ftd_show_crypto_accelerator_statistics | per-node only | VERY HIGH | multi-row |
| 17 | cluster exec show crypto accelerator usage | cisco_ftd_show_crypto_accelerator_usage | per-node only | LOW | multi-row |
| 18 | show traffic \| include drop | cisco_ftd_show_traffic_drop | none | LOW | multi-row |
| 19 | cluster exec show interface port-channel 10 | cisco_ftd_show_interface | per-node only | MEDIUM | 1 |
| 20 | cluster exec show interface port-channel 20 | (same as #19) | per-node only | MEDIUM | 1 |

**19 unique templates** (port-channel 10 and 20 share one template).

---

## Per-Command Detail

### 1. show version

**Output:** Per-node blocks with `----[ fp3140-N ]----` headers (note: different header format from other commands).

**Fields:**
- NODE — cluster node name (from header)
- MODEL — full model string including version
- UUID — device UUID
- LSP_VERSION — LSP release version
- VDB_VERSION — VDB version number

**Parsing:** Simple key-value pairs with ` : ` delimiter. One record per node.

### 2. show time

**Output:** Two lines — UTC and Localtime. No cluster headers.

**Fields:**
- UTC — full UTC timestamp string
- LOCALTIME — full local timestamp string

**Parsing:** Simplest template. Two regex matches, single record at EOF. No cluster awareness.

### 3. cluster exec show asp drop

**Output:** Per-node blocks with `fp3140-N(LOCAL)?:\*+` headers. Each node has Frame drop and Flow drop sections with "Last clearing" lines.

**Fields:**
- NODE — cluster node name (Filldown)
- SECTION — "Frame drop" or "Flow drop" (Filldown)
- NAME — drop reason description
- SHORT_NAME — parenthesized abbreviation
- COUNT — drop count

**Parsing:** Row-based with Filldown for NODE and SECTION. Same pattern as v1.0 `cisco_asa_show_asp_drop`. Empty sections (Flow drop) produce no records.

### 4. show cluster cpu usage

**Output:** Summary block + per-node blocks. Each has `CPU Utilization for 5 seconds = N%; 1 minute: N% 5 minutes: N%`.

**Fields:**
- NODE — "Summary" or node name (Filldown)
- CPU_5SEC — 5-second utilization percentage
- CPU_1MIN — 1-minute utilization percentage
- CPU_5MIN — 5-minute utilization percentage

**Parsing:** Single regex per block with three captures. One record per block.

### 5. cluster exec show cpu core

**Output:** Per-node blocks. Each has a header row `Core   5 sec  1 min  5 min` followed by rows like `Core 0  14.2%  1.7%  0.4%`.

**Fields:**
- NODE — cluster node name (Filldown)
- CORE — core number
- CPU_5SEC — 5-second percentage
- CPU_1MIN — 1-minute percentage
- CPU_5MIN — 5-minute percentage

**Parsing:** Tabular multi-row. One record per core per node. 28 cores × 3 nodes = 84 records.

### 6. cluster exec show asp inspect-dp snort

**Output:** Per-node blocks. Each has a header `Id Pid  Cpu-Usage  Conns  Segs/Pkts  Status` followed by instance rows and a Summary row.

**Fields:**
- NODE — cluster node name (Filldown)
- ID — instance ID
- PID — process ID
- CPU_TOTAL — total CPU percentage
- CPU_USR — user CPU percentage
- CPU_SYS — system CPU percentage
- CONNS — connection count
- SEGS_PKTS — segments/packets count
- STATUS — instance status (READY, etc.)

**Parsing:** Tabular with CPU usage broken into `tot (usr | sys)` sub-fields. Summary row at end of each node block. 32 instances + 1 summary per node.

### 7. show cluster memory

**Output:** Summary block + per-node blocks. Each has Free/Used/Total memory lines.

**Fields:**
- NODE — "Summary" or node name (Filldown)
- FREE_MEMORY — free bytes
- FREE_PERCENT — free percentage
- USED_MEMORY — used bytes
- USED_PERCENT — used percentage
- TOTAL_MEMORY — total bytes

**Parsing:** Three regex matches per block. One record per block. Summary + 3 nodes = 4 records.

### 8. cluster exec show snort statistics

**Output:** Per-node blocks. Each has Packet Counters, Flow Counters, and Miscellaneous Counters sections.

**Fields:**
- NODE — cluster node name (Filldown)
- PASSED_PACKETS, BLOCKED_PACKETS, INJECTED_PACKETS, BYPASSED_SNORT_DOWN, BYPASSED_SNORT_BUSY
- FAST_FORWARDED_FLOWS, BLACKLISTED_FLOWS
- START_OF_FLOW, END_OF_FLOW, DENIED_FLOW, FRAMES_FWD_BEFORE_DROP, INJECT_DROPPED
- TCP_ACK_BYPASS, TCP_META_ACK, PORTSCAN_EVENTS, DECODE_OPTIMIZED, DECODE_LEGACY

**Parsing:** Key-value pairs across 3 sections. One record per node (many fields). All counters are simple integer values with leading whitespace.

### 9. show cluster resource usage

**Output:** Summary block (16 resources) + per-node blocks (6 resources each). Tabular with columns: Resource, Current, Peak, Limit, Denied, Context.

**Fields:**
- NODE — "Summary" or node name (Filldown)
- RESOURCE — resource name (Required)
- CURRENT — current value
- PEAK — peak value or "N/A"
- LIMIT — limit value, "N/A", or "unlimited"
- DENIED — denied count
- CONTEXT — context name

**Parsing:** Tabular multi-row. Same pattern as v1.0 `cisco_asa_show_resource_usage`. Variable row count per block.

### 10. show cluster info packet-distribution

**Output:** Simple 3-column table with header: `Unit  Total Rcvd (pkt/sec)  Fwd (pkt/sec)  Locally Processed (%)`.

**Fields:**
- UNIT — node name
- TOTAL_RCVD — total received packets/sec
- FWD — forwarded packets/sec
- LOCALLY_PROCESSED — local processing percentage

**Parsing:** Simple tabular. No cluster headers — data is inherently per-node. 3 rows.

### 11. show cluster info load-monitor

**Output:** Unit name mapping section (`ID  Unit Name`), then two interval tables: "Last interval" and "Average of last 30 intervals". Each table has columns: Unit, Connections, Buffer drops, Memory usage, CPU usage.

**Fields:**
- UNIT_ID — numeric unit ID
- UNIT_NAME — node name (from mapping section)
- INTERVAL — "Last interval" or "Average of last 30 intervals" (Filldown)
- CONNECTIONS — connection count
- BUFFER_DROPS — buffer drop count
- MEMORY_USAGE — memory usage value
- CPU_USAGE — CPU usage value

**Parsing:** Complex — two-pass or multi-state. Unit mapping at top, then two tables referencing unit IDs. May need separate state for mapping vs data.

### 12. show cluster info health

**Output:** Member ID mapping, interface status matrix, unit overall health, service health matrix, cluster overall health.

**Fields:**
- Multiple record types or a wide flat record:
  - Member mapping: ID, NAME, IS_LOCAL
  - Interface health: INTERFACE, and per-node status columns
  - Unit health: per-node overall status
  - Service health: SERVICE, MONITOR_STATUS, and per-node status columns
  - CLUSTER_OVERALL — cluster-wide health

**Parsing:** HIGH complexity. Matrix format with variable columns matching member count. May need multi-state FSM or creative approach. Consider what get-asa-stats actually needs from this output.

### 13. show cluster conn count

**Output:** Summary line + per-node lines. Each line has inline comma-separated stats.

Summary format: `421 in use, fwd connection 668 in use, dir connection 1344 in use, centralized connection 0 in use (Cluster-wide aggregated)`

Per-node format: `146 in use, 147 most used, fwd connection 215 in use, 1990 most used, dir connection 408 in use, 3561 most used, centralized connection 0 in use, 7 most used`

**Fields:**
- NODE — "Summary" or node name (Filldown)
- CONNS_IN_USE — connection count
- CONNS_MOST_USED — most used (per-node only)
- FWD_IN_USE — forwarded connection count
- FWD_MOST_USED — most used (per-node only)
- DIR_IN_USE — director connection count
- DIR_MOST_USED — most used (per-node only)
- CENTRALIZED_IN_USE — centralized connection count
- CENTRALIZED_MOST_USED — most used (per-node only)

**Parsing:** Single-line regex per block. Summary has fewer fields than per-node.

### 14. cluster exec show route

**Output:** Per-node blocks. Each has route code legend header, "Gateway of last resort" line, then route entries. In sample data, no actual routes are present.

**Fields:**
- NODE — cluster node name (Filldown)
- PROTOCOL — route protocol code
- NETWORK — destination network
- MASK — subnet mask or prefix length
- NEXT_HOP — next hop IP
- INTERFACE — outgoing interface
- METRIC — route metric
- AD — administrative distance

**Parsing:** Standard routing table parser. Empty in sample but template must handle routes when present. Reference existing `cisco_asa_show_route` template.

### 15. cluster exec show snort tls-offload tracker

**Output:** Per-node blocks. Key-value pairs with wide spacing.

**Fields:**
- NODE — cluster node name (Filldown)
- TOTAL_CONNECTION, TOTAL_RSA_KEY_EXCHANGE_2K, TOTAL_CIPHER_SUITE_ENCR_AES
- TOTAL_CIPHER_SUITE_HASH_SHA1, TOTAL_CKE_PMS_DECRYPTED
- TOTAL_RECORD_DECRYPTED, TOTAL_RECORD_ENCRYPTED
- TOTAL_CONNECTION_W_DUR — includes duration threshold in parens
- AVG_CONNECTION_DURATION, AVG_HANDSHAKE_TIME, AVG_CKE_PMS_DECRYPT_TIME
- CONCURRENT_CONNECTION, CPS_ATTEMPTED, CPS_COMPLETED

**Parsing:** Simple key-value. One record per node. 14 fields per record.

### 16. cluster exec show crypto accelerator statistics

**Output:** Per-node blocks. Each node has: Capability section, Global Statistics, then per-Accelerator sections (Accelerator 0, 1). Each accelerator has nested subsections: Input/Output/Offloaded statistics, DH/RSA/ECDSA/EDDSA/SSL/RNG/HMAC statistics.

**Fields (Global):**
- NODE, SUPPORTS_HW_CRYPTO, TLS_OFFLOAD_MODE, SUPPORTS_MODULAR_HW, MAX_ACCELERATORS
- MAX_CRYPTO_THROUGHPUT, MAX_CRYPTO_CONNECTIONS, ACTIVE_ACCELERATORS, NON_OP_ACCELERATORS
- GLOBAL_INPUT_PACKETS, GLOBAL_INPUT_BYTES, GLOBAL_OUTPUT_PACKETS, GLOBAL_OUTPUT_ERROR_PACKETS, GLOBAL_OUTPUT_BYTES

**Fields (Per-Accelerator):**
- ACCELERATOR_ID, STATUS, ENGINE_TYPE, SLOT, ACTIVE_TIME, TOTAL_TRANSFORMS, TOTAL_DROPPED
- Plus 30+ sub-fields for Input/Output/DH/RSA/ECDSA/EDDSA/SSL/RNG/HMAC stats

**Parsing:** VERY HIGH complexity. Deeply hierarchical with [Section] headers. ~140 lines per node, ~420 lines total. Consider: does get-asa-stats need ALL fields or just Global Statistics + key accelerator metrics?

### 17. cluster exec show crypto accelerator usage

**Output:** Per-node blocks. Two lines per node: IPSec/SSL cores + Asymmetric cores.

**Fields:**
- NODE — cluster node name (Filldown)
- IPSEC_SSL_CORES — number of IPSec/SSL crypto cores
- IPSEC_SSL_UTILIZATION — utilization percentage
- ASYMMETRIC_CORES — number of asymmetric crypto cores
- ASYMMETRIC_UTILIZATION — utilization percentage

**Parsing:** Simple. Two regex matches per node. One record per node.

### 18. show traffic | include drop

**Output:** Flat list of alternating 1-minute and 5-minute drop rate lines. No cluster headers. No interface identification in filtered output.

**Fields:**
- ONE_MIN_DROP_RATE — 1-minute drop rate in pkts/sec
- FIVE_MIN_DROP_RATE — 5-minute drop rate in pkts/sec

**Parsing:** Pairs of lines. Each pair is one interface's drop rates. 12 pairs in sample = 12 records. Needs synthetic command name `show traffic drop`.

**Note:** Without interface names in filtered output, records are positional only. May need to just capture all rates as a flat list.

### 19-20. cluster exec show interface port-channel 10/20

**Output:** Per-node blocks. Each has interface status, hardware info, MAC/MTU/IP, traffic statistics with packet/byte counters and rate lines.

**Fields:**
- NODE — cluster node name (Filldown)
- INTERFACE — interface name (e.g., "Port-channel10")
- NAMEIF — interface nameif (e.g., "Outside")
- STATUS — link status
- LINE_PROTOCOL — line protocol status
- HARDWARE — hardware type
- BANDWIDTH — bandwidth in Mbps
- DELAY — delay in usec
- MAC_ADDRESS — MAC address
- MTU — MTU value
- IP_ADDRESS — IP address
- SUBNET_MASK — subnet mask
- PACKETS_INPUT, BYTES_INPUT — input counters
- PACKETS_OUTPUT, BYTES_OUTPUT — output counters
- PACKETS_DROPPED — dropped packet count
- INPUT_RATE_1MIN, INPUT_BYTES_1MIN — 1-minute input rates
- OUTPUT_RATE_1MIN, OUTPUT_BYTES_1MIN — 1-minute output rates
- DROP_RATE_1MIN — 1-minute drop rate
- INPUT_RATE_5MIN, INPUT_BYTES_5MIN — 5-minute input rates
- OUTPUT_RATE_5MIN, OUTPUT_BYTES_5MIN — 5-minute output rates
- DROP_RATE_5MIN — 5-minute drop rate

**Parsing:** One template handles both port-channel 10 and 20. Multi-field single record per node. Similar to v1.0 `cisco_asa_show_interface` but with cluster NODE field.

---

## Complexity Distribution

- **LOW (8):** show_version, show_time, show_cluster_cpu_usage, show_cluster_memory, show_cluster_info_packet_distribution, show_route, show_snort_tls_offload_tracker, show_crypto_accelerator_usage
- **MEDIUM (7):** show_asp_drop, show_cpu_core, show_asp_inspect_dp_snort, show_snort_statistics, show_cluster_resource_usage, show_cluster_conn_count, show_interface
- **HIGH (3):** show_cluster_info_load_monitor, show_cluster_info_health, show_traffic_drop (unique format)
- **VERY HIGH (1):** show_crypto_accelerator_statistics

## Phase Grouping Recommendation

1. **Phase 1 — Simple flat commands (8 templates):** Establish the cluster header pattern with easiest commands first
2. **Phase 2 — Tabular cluster commands (7 templates):** Multi-row per-node output
3. **Phase 3 — Complex/hierarchical (4 templates):** Matrix formats, deep nesting, pipe-filtered
