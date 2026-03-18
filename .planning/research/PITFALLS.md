# Pitfalls Research — v2.0 FTD Cluster Templates

**Focus:** Risks, gotchas, and failure modes for 19 FTD TextFSM templates
**Confidence:** HIGH — based on v1.0 experience and FTD output analysis

---

## Critical Pitfalls (P1 — will break templates if ignored)

### P1.1: Cluster header regex must handle (LOCAL) suffix
The control-plane node has `fp3140-1(LOCAL):****` while data nodes have `fp3140-2:****`. The regex must use optional group:
```
^\s*(\S+?)(?:\(LOCAL\))?:\*{5,}
```
**Risk:** Without `(?:\(LOCAL\))?`, the NODE field captures `fp3140-1(LOCAL)` instead of `fp3140-1`.

### P1.2: "Usage Summary In Cluster" looks like a node header
```
Usage Summary In Cluster:*********************************************
```
This line ends with `:\*+` just like node headers. The NODE regex `(\S+?)(?:\(LOCAL\))?:\*{5,}` would match `Cluster` as NODE.
**Mitigation:** Either:
- Use `^\s*(fp\S+?)(?:\(LOCAL\))?:\*{5,}` to anchor to `fp` prefix
- Add a separate rule to skip/match the summary line first
- Accept "Cluster" as a NODE value and document it

### P1.3: show version uses different header format
```
--------------------[ fp3140-1 ]--------------------
```
Not the standard `fp3140-N:\*+` format. This template needs its own header regex:
```
^-{5,}\[\s*(\S+)\s*\]-{5,}
```

### P1.4: Index ordering — longer filenames must come first
CI enforces that within a platform group, longer template filenames precede shorter ones. Critical pairs:
- `cisco_ftd_show_cluster_info_packet_distribution` before `cisco_ftd_show_cluster_info_load_monitor` before `cisco_ftd_show_cluster_info_health`
- `cisco_ftd_show_cluster_resource_usage` before `cisco_ftd_show_cluster_memory` before `cisco_ftd_show_cluster_cpu_usage`
- `cisco_ftd_show_crypto_accelerator_statistics` before `cisco_ftd_show_crypto_accelerator_usage`
- `cisco_ftd_show_snort_tls_offload_tracker` before `cisco_ftd_show_snort_statistics`

**Risk:** Adding templates one at a time may require reordering existing entries.

### P1.5: Filldown NODE not clearing between nodes
When a new node header appears, `Value Filldown NODE` retains the previous node's name until the new header matches. If the header match rule doesn't fire (e.g., whitespace mismatch), all subsequent records get the wrong NODE.
**Mitigation:** Always test with multi-node output. Verify NODE changes correctly between blocks.

---

## Significant Pitfalls (P2 — will cause test failures)

### P2.1: Empty sections produce no records
`cluster exec show asp drop` has empty "Flow drop" sections (header but no data lines). The template must not emit empty records for these sections.
**Mitigation:** Use `Value Required NAME` so records without a drop reason name are discarded.

### P2.2: show asp inspect-dp snort has Summary row
Each node block ends with a `Summary` row that looks like a data row but has different formatting:
```
  Summary   61% ( 61%|  0%)  83         22
```
vs normal rows:
```
  0  62413  58% ( 57%|  0%)   6          1        READY
```
Summary has no PID and no STATUS. Template must either skip it or handle it as a special case.

### P2.3: show cluster conn count has two different line formats
Summary: `421 in use, fwd connection 668 in use, dir connection 1344 in use, centralized connection 0 in use (Cluster-wide aggregated)`
Per-node: `146 in use, 147 most used, fwd connection 215 in use, 1990 most used, ...`
Per-node lines have `most used` fields that summary lacks. Need two regex patterns or optional groups.

### P2.4: YAML fixture quoting convention
All v1.0 fixtures quote values as strings: `"96"` not `96`, `"77"` not `77`. FTD fixtures must follow the same convention for consistency.

### P2.5: show route with empty routing tables
Sample data has route code legends and "Gateway of last resort" but no actual routes. Template must handle this gracefully — zero records is valid output. Test fixtures should verify empty result.

### P2.6: show traffic | include drop lacks context
Filtered output has no interface names — just alternating 1-minute and 5-minute drop rate lines. Without context, records are positional. Consider whether each pair should be a record, or if all rates should be captured differently.

---

## Minor Pitfalls (P3 — quality/maintainability concerns)

### P3.1: show crypto accelerator statistics is enormous
~140 lines per node, ~420 total. The TextFSM template will need 30+ Values and multiple states for the nested [Section] headers. Consider whether all fields are actually needed by get-asa-stats or if a simplified template suffices.

### P3.2: show cluster info health matrix format
```
                         0        1        2
Port-channel48           up       up       up
```
Columns are node IDs, not names. Need the member mapping section to resolve IDs to names. This is the most complex parsing challenge — may need a multi-state FSM that first captures the mapping, then processes the matrix.

### P3.3: show cluster info load-monitor has two interval sections
"Last interval" and "Average of last 30 intervals" have identical table structure but different labels. Need Filldown INTERVAL to distinguish them.

### P3.4: Port-channel template must not hardcode interface number
The index regex `sh[[ow]] int[[erface]]` matches any `show interface` variant. Template parses the interface name from output, not from the command. Port-channel 10 and 20 both work with one template.

### P3.5: N/A and unlimited in resource usage
`show cluster resource usage` has `N/A` and `unlimited` as valid values for Peak and Limit columns. Template regex must accept these non-numeric values.

---

## Lessons from v1.0

| v1.0 Issue | v2.0 Relevance |
|------------|----------------|
| Row-based asp_drop was better than 117-column | FTD asp_drop should use row-based from the start |
| Filldown SECTION worked well for multi-block | Apply same pattern to FTD multi-section commands |
| `Value Required` prevents empty records | Use on all multi-row templates' primary field |
| Index ordering caused CI failures | Pre-calculate all 19 entries' ordering before adding any |
| YAML string quoting caught by tests | Quote all fixture values from the start |
