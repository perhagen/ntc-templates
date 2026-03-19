# Private Fork: ASA/FTD Templates for get-asa-stats

This is a private fork of [ntc-templates](https://github.com/networktocode/ntc-templates) with custom TextFSM templates for Cisco ASA and FTD firewall health/performance monitoring. All custom templates are designed for use with the companion [get-asa-stats](https://github.com/phagen/get-asa-stats) project.

## What's Different from Upstream

This fork adds **31 custom templates** (12 cisco_asa + 19 cisco_ftd) to the upstream library's 900+ templates. All upstream templates remain unchanged and functional.

## Custom Templates

### cisco_asa (12 templates) — v1.0

Templates for ASA 9.8(4) health monitoring.

| Template | Command | Fields | Notes |
|----------|---------|--------|-------|
| `cisco_asa_show_cpu` | `show cpu` | CPU_5SEC, CPU_1MIN, CPU_5MIN | New |
| `cisco_asa_show_conn_count` | `show conn count` | CURRENT, MOST_USED | New |
| `cisco_asa_show_clock` | `show clock` | TIME, TIMEZONE, DAY_OF_WEEK, MONTH, DAY, YEAR | New |
| `cisco_asa_show_memory` | `show memory` | FREE_MEMORY, FREE_MEMORY_PERCENT, USED_MEMORY, USED_MEMORY_PERCENT, TOTAL_MEMORY | New |
| `cisco_asa_show_cpu_core` | `show cpu core` | CORE, CPU_5SEC, CPU_1MIN, CPU_5MIN | New |
| `cisco_asa_show_version` | `show version` | VERSION, UPTIME, HOSTNAME, HARDWARE, IMAGE + extras | Modified |
| `cisco_asa_show_resource_usage` | `show resource usage` | RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT | Modified |
| `cisco_asa_show_asp_drop` | `show asp drop` | SECTION, NAME, SHORT_NAME, COUNT | Replaced (row-based) |
| `cisco_asa_show_interface` | `show interface` | 20+ fields including traffic stats and hardware counters | Modified |
| `cisco_asa_show_traffic_drop` | `show traffic drop`* | DROP_RATE_1MIN, DROP_RATE_5MIN | New (synthetic) |
| `cisco_asa_show_resource_usage_detail_memory` | `show resource usage detail memory`* | RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT | New (synthetic) |
| `cisco_asa_show_traffic_summary` | `show traffic summary`* | INTERFACE, DIRECTION, RATE_1MIN, RATE_5MIN | New (synthetic) |

*Synthetic command names for pipe-filtered commands (e.g., `show traffic | include drop` → `show traffic drop`).

### cisco_ftd (19 templates) — v2.0

Templates for FTD v7.2.3 on a 3-node FP3140 cluster. Most templates include a `NODE` field identifying the source cluster node (fp3140-1, fp3140-2, fp3140-3).

| Template | Command | Fields | Records |
|----------|---------|--------|---------|
| `cisco_ftd_show_time` | `show time` | UTC, LOCALTIME | 1 |
| `cisco_ftd_show_version` | `show version` | NODE, MODEL, UUID, LSP_VERSION, VDB_VERSION | 1/node |
| `cisco_ftd_show_cluster_cpu_usage` | `show cluster cpu usage` | NODE, CPU_5SEC, CPU_1MIN, CPU_5MIN | 1+3 |
| `cisco_ftd_show_cluster_memory` | `show cluster memory` | NODE, FREE_MEMORY, FREE_PERCENT, USED_MEMORY, USED_PERCENT, TOTAL_MEMORY | 1+3 |
| `cisco_ftd_show_crypto_accelerator_usage` | `show crypto accelerator usage` | NODE, IPSEC_SSL_CORES, IPSEC_SSL_UTILIZATION, ASYMMETRIC_CORES, ASYMMETRIC_UTILIZATION | 3 |
| `cisco_ftd_show_cpu_core` | `show cpu core` | NODE, CORE, CPU_5SEC, CPU_1MIN, CPU_5MIN | 84 |
| `cisco_ftd_show_asp_drop` | `show asp drop` | NODE, SECTION, NAME, SHORT_NAME, COUNT | varies |
| `cisco_ftd_show_cluster_resource_usage` | `show cluster resource usage` | NODE, RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT | ~28-34 |
| `cisco_ftd_show_cluster_info_packet-distribution` | `show cluster info packet-distribution` | UNIT, TOTAL_RCVD, FWD, LOCALLY_PROCESSED | 3 |
| `cisco_ftd_show_snort_tls-offload_tracker` | `show snort tls-offload tracker` | NODE + 14 counter fields | 3 |
| `cisco_ftd_show_cluster_conn_count` | `show cluster conn count` | NODE, IN_USE, MOST_USED, FWD_IN_USE, FWD_MOST_USED, DIR_IN_USE, DIR_MOST_USED, CENTRALIZED_IN_USE, CENTRALIZED_MOST_USED | 4 |
| `cisco_ftd_show_snort_statistics` | `show snort statistics` | NODE + 17 counter fields | 3 |
| `cisco_ftd_show_asp_inspect-dp_snort` | `show asp inspect-dp snort` | NODE, ID, PID, CPU_TOTAL, CPU_USR, CPU_SYS, CONNS, SEGS_PKTS, STATUS | 96 |
| `cisco_ftd_show_interface` | `show interface` | NODE + 26 interface fields | 3 |
| `cisco_ftd_show_traffic_drop` | `show traffic drop`* | DROP_RATE_1MIN, DROP_RATE_5MIN | 12 |
| `cisco_ftd_show_route` | `show route` | NODE + routing fields | 0 (empty tables) |
| `cisco_ftd_show_cluster_info_load-monitor` | `show cluster info load-monitor` | INTERVAL, UNIT_ID, CONNECTIONS, BUFFER_DROPS, MEMORY_USAGE, CPU_USAGE | 6 |
| `cisco_ftd_show_cluster_info_health` | `show cluster info health` | NAME, MONITOR, STATUS_0, STATUS_1, STATUS_2 | 8 |
| `cisco_ftd_show_crypto_accelerator_statistics` | `show crypto accelerator statistics` | NODE + 56 fields (capabilities, globals, per-accelerator stats) | 6 |

*Synthetic command name for `show traffic | include drop`.

## Cluster-Aware Parsing Patterns

FTD cluster commands produce per-node output blocks. Three header formats are handled:

**Standard cluster header** — most commands:
```
fp3140-1(LOCAL):******************************************************
```
Parsed with `Value Filldown NODE (\S+?)` and non-greedy regex to strip `(LOCAL)`.

**Bracket header** — `show version`:
```
--------------------[ fp3140-1 ]--------------------
```

**Summary + per-node** — `show cluster cpu usage`, `show cluster memory`:
```
Usage Summary In Cluster:*********************************************
```
Sets `NODE=Cluster` for the aggregate record.

## Key Design Decisions

- **All values are strings** in TextFSM output (ntc-templates convention). Consumers handle type conversion.
- **No `-> Continue` on header rules** — TextFSM's `^. -> Error` catch-all fires on the same line if Continue is used.
- **Synthetic command names** for pipe-filtered commands (`show traffic | include drop` → `show traffic drop`).
- **Row-based asp drop** design captures each drop reason as a separate record (vs wide-column format).
- **Index ordering** follows CI-enforced longest-filename-first within each platform group.
- **`cluster exec` prefix** is handled via optional regex in the index, not in template filenames.

## Test Data

- **ASA**: `get-asa-stats/mock_device_responses.yaml` — ASA 9.8(4) CLI output
- **FTD**: `get-asa-stats/ftd_device_responses.yaml` — FTD v7.2.3 cluster CLI output
- **FTD sessions**: `get-asa-stats/ftd-examples.txt` — 10 polling sessions from a live cluster

## Tools

### parse_ftd_examples.py

Parses an FTD session log file through TextFSM templates. Handles session delimiters (`-----BEGIN-----`/`-----END-----`), command prompts (`> `), echoed queued commands, and `cluster exec` prefix mapping.

```bash
# List sessions with timestamps
python parse_ftd_examples.py ftd-examples.txt --list

# Parse all sessions, show record counts
python parse_ftd_examples.py ftd-examples.txt --summary

# Parse single session with full detail
python parse_ftd_examples.py ftd-examples.txt --session 1

# Filter to specific command
python parse_ftd_examples.py ftd-examples.txt --command "show version"

# JSON output (numeric values coerced to int/float)
python parse_ftd_examples.py ftd-examples.txt --session 1 --json
```

## Running Tests

```bash
# All tests (4839 total)
.venv/bin/pytest tests/

# FTD templates only
.venv/bin/pytest tests/cisco_ftd/

# ASA templates only
.venv/bin/pytest tests/cisco_asa/
```
