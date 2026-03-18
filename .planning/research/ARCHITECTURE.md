# Architecture Research — v2.0 FTD Cluster Templates

**Focus:** Template architecture, naming, cluster parsing patterns, and phase grouping
**Confidence:** HIGH

---

## Template Inventory

**19 unique templates** needed (not 20): `show interface port-channel 10` and `show interface port-channel 20` share one parameterized template.

## Cluster Header Formats

Three distinct header formats identified in FTD output:

### Format A — Standard cluster exec headers
```
fp3140-1(LOCAL):******************************************************
fp3140-2:*************************************************************
fp3140-3:*************************************************************
```
Used by: show asp drop, show cpu core, show asp inspect-dp snort, show snort statistics, show snort tls-offload tracker, show crypto accelerator statistics, show crypto accelerator usage, show interface, show route

**Regex:** `^\s*(\S+?)(?:\(LOCAL\))?:\*{5,}`

### Format B — Summary + per-node blocks
```
Usage Summary In Cluster:*********************************************
fp3140-1(LOCAL):******************************************************
fp3140-2:*************************************************************
```
Used by: show cluster cpu usage, show cluster memory, show cluster resource usage, show cluster conn count

**Strategy:** Skip the summary block or parse it as NODE="Summary". Per-node blocks use same regex as Format A.

### Format C — Unique formats
- `show version`: `--------------------[ fp3140-1 ]--------------------` (bracket headers)
- `show cluster info packet-distribution`: No headers — data rows contain unit names
- `show cluster info load-monitor`: `ID  Unit Name` mapping table
- `show cluster info health`: Member ID mapping + matrix columns
- `show time`: No cluster output at all
- `show traffic | include drop`: No cluster output

## Foundational Pattern: Value Filldown NODE

Every cluster-aware template uses:
```
Value Filldown NODE (\S+)
```

State machine matches cluster headers:
```
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,} -> Continue
```

The `Continue` action captures NODE without consuming the line, allowing the same line to be processed by other rules if needed. For Format B, "Usage Summary In Cluster" is either skipped or NODE defaults to "Summary".

## Naming Conventions

### Drop "cluster exec" from template names
`cluster exec` is a transport prefix, not command identity. The index regex handles it:

| Command | Template File | Index Command Pattern |
|---------|---------------|----------------------|
| `cluster exec show asp drop` | `cisco_ftd_show_asp_drop.textfsm` | `sh[[ow]] asp dr[[op]]` |
| `cluster exec show cpu core` | `cisco_ftd_show_cpu_core.textfsm` | `sh[[ow]] cpu co[[re]]` |
| `show cluster cpu usage` | `cisco_ftd_show_cluster_cpu_usage.textfsm` | `sh[[ow]] cl[[uster]] cp[[u]] us[[age]]` |

The index can optionally match the `cluster exec` prefix with `(?:cl[[uster]]\s+e[[xec]]\s+)?` if needed for dispatch.

### Synthetic naming for pipe-filtered commands
`show traffic | include drop` → `cisco_ftd_show_traffic_drop.textfsm` (same pattern as v1.0 ASA)

### Port-channel template
One template `cisco_ftd_show_interface.textfsm` handles all `show interface` variants. Index entry regex: `sh[[ow]] int[[erface]]`

## Template File List (19)

```
cisco_ftd_show_asp_drop.textfsm
cisco_ftd_show_asp_inspect_dp_snort.textfsm
cisco_ftd_show_cluster_conn_count.textfsm
cisco_ftd_show_cluster_cpu_usage.textfsm
cisco_ftd_show_cluster_info_health.textfsm
cisco_ftd_show_cluster_info_load_monitor.textfsm
cisco_ftd_show_cluster_info_packet_distribution.textfsm
cisco_ftd_show_cluster_memory.textfsm
cisco_ftd_show_cluster_resource_usage.textfsm
cisco_ftd_show_cpu_core.textfsm
cisco_ftd_show_crypto_accelerator_statistics.textfsm
cisco_ftd_show_crypto_accelerator_usage.textfsm
cisco_ftd_show_interface.textfsm
cisco_ftd_show_route.textfsm
cisco_ftd_show_snort_statistics.textfsm
cisco_ftd_show_snort_tls_offload_tracker.textfsm
cisco_ftd_show_time.textfsm
cisco_ftd_show_traffic_drop.textfsm
cisco_ftd_show_version.textfsm
```

## Reusable Patterns from v1.0

| v1.0 ASA Template | v2.0 FTD Adaptation | Change Needed |
|-------------------|---------------------|---------------|
| show_asp_drop | show_asp_drop | Add NODE Filldown, same SECTION Filldown pattern |
| show_resource_usage | show_cluster_resource_usage | Add NODE Filldown, same tabular pattern |
| show_interface | show_interface | Add NODE Filldown, similar field set |
| show_version | show_version | Different fields entirely (FTD format differs) |
| show_traffic_drop | show_traffic_drop | Different output (no cluster, just rate lines) |

8 of 19 templates are direct adaptations of v1.0 ASA patterns (add NODE + minor format adjustments).

## Phase Grouping Recommendation

### Phase 1 — Foundation (5 templates)
Establish all cluster header patterns with simplest commands:
- `show_time` (no cluster — baseline)
- `show_version` (bracket header format)
- `show_cluster_cpu_usage` (summary + per-node, simple values)
- `show_cluster_memory` (summary + per-node, simple values)
- `show_crypto_accelerator_usage` (per-node, 2 lines each)

### Phase 2 — Tabular Cluster (6 templates)
Multi-row per-node output, familiar patterns:
- `show_cpu_core` (tabular per-node)
- `show_asp_drop` (row-based with Filldown SECTION, v1.0 pattern)
- `show_cluster_resource_usage` (tabular, v1.0 pattern)
- `show_cluster_info_packet_distribution` (simple table)
- `show_snort_tls_offload_tracker` (key-value per-node)
- `show_cluster_conn_count` (inline stats per-node)

### Phase 3 — Multi-Section (4 templates)
Templates with multiple distinct sections per node:
- `show_snort_statistics` (3 counter sections per node)
- `show_asp_inspect_dp_snort` (table with summary row)
- `show_interface` (multi-field single record, v1.0 adaptation)
- `show_traffic_drop` (pipe-filtered, synthetic name)

### Phase 4 — Complex (4 templates)
Novel FSM designs:
- `show_route` (standard routing table + NODE)
- `show_cluster_info_load_monitor` (unit mapping + interval tables)
- `show_cluster_info_health` (matrix format, most complex)
- `show_crypto_accelerator_statistics` (deeply nested hierarchical)

## Open Questions

- **show cluster info health matrix**: Nodes as columns is unusual for TextFSM. May need transposed approach where each cell produces a record with (INTERFACE, NODE, STATUS) fields.
- **show traffic | include drop**: Without interface names in filtered output, records are positional. May just capture rate pairs.
