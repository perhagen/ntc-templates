# Phase 7: FTD Complex Templates - Research

**Researched:** 2026-03-18
**Domain:** TextFSM template authoring for Cisco FTD complex command outputs
**Confidence:** HIGH

## Summary

Phase 7 delivers four cisco_ftd TextFSM templates with novel parsing challenges that go beyond the standard patterns established in Phases 4-6. The four commands are: `show route` (empty routing tables per node), `show cluster info load-monitor` (unit mapping + dual interval tables), `show cluster info health` (member mapping + matrix format with column-based node IDs), and `show crypto accelerator statistics` (deeply nested hierarchical output, 413 lines, 2 accelerators per node with varying subsection structures).

Analysis of the actual FTD device output reveals that `show route` is the simplest (zero records expected -- all routing tables are empty), `show cluster info load-monitor` is moderate (15 lines, clean tabular with two interval sections), `show cluster info health` requires creative transposition (matrix columns are node IDs, not row data), and `show crypto accelerator statistics` is the most complex (per-accelerator records with 40+ fields across nested subsections, with structural differences between software Accelerator 0 and hardware Accelerator 1).

**Primary recommendation:** Implement in order of increasing complexity: show_route (zero-record), show_cluster_info_load-monitor (tabular with Filldown INTERVAL), show_cluster_info_health (matrix transposition), show_crypto_accelerator_statistics (per-accelerator multi-state FSM). Split into 2 plans: first three templates in Plan 1, crypto accelerator in Plan 2 (most complex, deserves isolated focus).

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- Standard cluster header: `^\s*(\S+?)(?:\(LOCAL\))?:\*{5,}` with `Value Filldown NODE`
- No `-> Continue` on cluster header rules
- Non-greedy `\S+?` for NODE to strip (LOCAL) suffix
- Hyphenated CLI commands use hyphens in filenames
- "cluster exec" dropped from template names (handled via index regex)
- show route: Standard routing table format, per-node blocks with cluster headers, empty routing tables valid (zero records)
- show cluster info load-monitor: Two sections (Last interval / Average of last 30 intervals), unit-to-ID mapping then metric tables, Filldown INTERVAL
- show cluster info health: Member mapping section, interface/service health matrices, matrix columns are node IDs
- show crypto accelerator statistics: ~413 lines, nested [Section] headers, 30+ counter fields, consider simplified if too complex

### Claude's Discretion
- Exact Value field names and regex patterns
- Number and grouping of plans
- Whether to simplify show_crypto_accelerator_statistics (subset of fields vs all)
- Transposition approach for show_cluster_info_health matrix
- Whether show_cluster_info_load_monitor produces per-unit or per-metric records

### Deferred Ideas (OUT OF SCOPE)
None
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| FTD-16 | TextFSM template for `show route` with NODE + standard routing table fields | Empty routing tables confirmed -- zero records expected. Standard cluster header pattern. Template needs route code fields but will produce 0 records with current data. |
| FTD-17 | TextFSM template for `show cluster info load-monitor` with unit mapping + interval tables | 15-line output analyzed: ID-to-name mapping table, then metric table repeated for 2 intervals. Filldown INTERVAL distinguishes sections. 6 records (3 units x 2 intervals). |
| FTD-18 | TextFSM template for `show cluster info health` with member mapping, interface/service health matrices | 16-line output with member mapping, 4 interface rows, 2 service rows, cluster overall. Matrix transposition needed -- one record per interface/service per node. |
| FTD-19 | TextFSM template for `show crypto accelerator statistics` with NODE + capability/global/per-accelerator fields | 413-line output, 2 accelerators per node (software + hardware), Accelerator 1 has extra Offloaded sections. Per-accelerator records with Filldown NODE. |
</phase_requirements>

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| textfsm | 1.1.3 | Template parsing engine | Project standard, installed in .venv |
| pytest | 8.x | Test runner | Existing framework, 4823 tests passing |

### Supporting
No additional libraries needed. All patterns reuse established Phase 4-6 infrastructure.

**Installation:** Nothing new needed.

## Architecture Patterns

### Recommended Project Structure
```
ntc_templates/templates/
  cisco_ftd_show_route.textfsm
  cisco_ftd_show_cluster_info_load-monitor.textfsm
  cisco_ftd_show_cluster_info_health.textfsm
  cisco_ftd_show_crypto_accelerator_statistics.textfsm
  index  (4 new entries added)
tests/cisco_ftd/
  show_route/
    cisco_ftd_show_route.raw
    cisco_ftd_show_route.yml
  show_cluster_info_load-monitor/
    cisco_ftd_show_cluster_info_load-monitor.raw
    cisco_ftd_show_cluster_info_load-monitor.yml
  show_cluster_info_health/
    cisco_ftd_show_cluster_info_health.raw
    cisco_ftd_show_cluster_info_health.yml
  show_crypto_accelerator_statistics/
    cisco_ftd_show_crypto_accelerator_statistics.raw
    cisco_ftd_show_crypto_accelerator_statistics.yml
```

### Pattern 1: show_route -- Zero-Record Cluster Template
**What:** Standard cluster header + routing table parser that produces 0 records when tables are empty.
**Source data (42 lines, 3 nodes):**
```
fp3140-1(LOCAL):******************************************************

Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area
       ...
Gateway of last resort is not set


```
Each node has the route codes legend and "Gateway of last resort" but zero actual routes.

**Design:**
- Values: NODE (Filldown), PROTOCOL, TYPE, NETWORK, MASK, DISTANCE, METRIC, NEXT_HOP, LAST_UPDATE, INTERFACE
- Value Required NETWORK -- ensures no records emitted for empty tables
- Standard cluster header rule: `^\s*${NODE}(?:\(LOCAL\))?:\*{5,}`
- Route line regex: `^\s*${PROTOCOL}${TYPE}\s+${NETWORK}\s+${MASK}` etc.
- Expected records: **0** (all routing tables empty in source data)
- YAML fixture: `parsed_sample: []` (empty list)

**Why zero records is valid:** The template must be structurally correct for when routes exist, but with the current data all tables are empty. The `Value Required NETWORK` ensures no spurious records from header/legend lines.

### Pattern 2: show_cluster_info_load-monitor -- Filldown INTERVAL with Unit Mapping
**What:** Two-section output with unit ID-to-name mapping followed by metric tables.
**Source data (15 lines):**
```
ID  Unit Name
 0  fp3140-1
 1  fp3140-2
 2  fp3140-3
Information from all units with 20 second interval:
Unit     Connections    Buffer drops     Memory usage     CPU usage
Last interval:
   0          22            0                22               0
   1          25            0                22               0
   2          17            0                22               0
Average of last 30 intervals:
   0          22            0                22               0
   1          24            0                22               0
   2          17            0                22               0
```

**Design -- Per-unit records with Filldown INTERVAL:**
- Values: UNIT_ID, UNIT_NAME, INTERVAL (Filldown), CONNECTIONS, BUFFER_DROPS, MEMORY_USAGE, CPU_USAGE
- Use a multi-state FSM:
  - State `Start` -> parse ID/Name mapping rows, transition to `Metrics` on "Last interval:"
  - State `Metrics` -> parse metric rows with Record, Filldown INTERVAL distinguishes sections
- The unit ID-to-name mapping at the top creates a lookup challenge. Two approaches:
  - **Option A (Recommended):** Parse unit mapping in first state, store UNIT_NAME via Filldown per ID. But TextFSM can only Filldown one value -- this won't work for 3 units.
  - **Option B (Practical):** Skip the mapping section entirely. Capture UNIT_ID (0, 1, 2) in the metric rows. Consumers can join with unit names externally. This avoids the TextFSM limitation.
  - **Option C (Hybrid):** Capture the mapping as separate records with a different record type. Overcomplicates.

**Recommendation: Option B.** Capture UNIT_ID + metrics per row. The mapping is just 3 static entries and can be provided separately if needed. This produces 6 records (3 units x 2 intervals).

- Filldown INTERVAL set by matching `^Last\s+interval:` -> "Last" and `^Average\s+of\s+last\s+30\s+intervals:` -> "Average"
- Value Required UNIT_ID ensures no records from header lines
- Expected records: **6**

**Note:** This is NOT a cluster-exec command (no `cluster exec` prefix in YAML key, no per-node headers). It's a native cluster command like `show cluster info packet-distribution`. No NODE field needed.

### Pattern 3: show_cluster_info_health -- Matrix Transposition
**What:** Matrix format where columns are node IDs and rows are interfaces/services.
**Source data (16 lines):**
```
Member ID to name mapping:
  0 - fp3140-1(myself)   1 - fp3140-2   2 - fp3140-3

                         0        1        2
Port-channel48           up       up       up
Management1/1            up       up       up
Port-channel10           up       up       up
Port-channel20           up       up       up

Unit overall             healthy   healthy   healthy
Service health status:
                         0        1        2
diskstatus  (monitor on) up       up       up
snort       (monitor on) up       up       up
Cluster overall          healthy
```

**Design challenge:** The matrix has 3 columns (one per node). TextFSM processes line-by-line, so each row produces values for all 3 nodes simultaneously. Two approaches:

**Approach A -- One record per row (wide format):**
- Values: NAME, STATUS_0, STATUS_1, STATUS_2
- Each interface/service line becomes one record with all 3 node statuses
- Pro: Simple, natural TextFSM pattern
- Con: Column names are hardcoded to 3 nodes; consumers must know column semantics

**Approach B -- One record per cell (long format / transposition):**
- Values: NAME, MEMBER_ID, STATUS
- Each interface line produces 3 records (one per node)
- Pro: Normalized, extensible to any number of nodes
- Con: Requires `-> Continue` and multi-state tricks to emit 3 records per line, which is very complex in TextFSM

**Recommendation: Approach A (wide format).** TextFSM is not well-suited for transposition. Wide format is straightforward and the node count (3) is fixed for this cluster. Fields:
- SECTION (Filldown) -- "Interface" or "Service" or "Overall"
- NAME -- interface/service name (e.g., "Port-channel48", "diskstatus", "Unit overall", "Cluster overall")
- STATUS_0, STATUS_1, STATUS_2 -- status per member ID
- MONITOR -- optional "(monitor on)" annotation for services

**Record breakdown:**
1. Interface section header row (column IDs) -- skip, not a data row
2. Port-channel48: up, up, up
3. Management1/1: up, up, up
4. Port-channel10: up, up, up
5. Port-channel20: up, up, up
6. Unit overall: healthy, healthy, healthy
7. Service section header row -- skip
8. diskstatus (monitor on): up, up, up
9. snort (monitor on): up, up, up
10. Cluster overall: healthy (single value, no per-node)

Expected records: **8** (4 interfaces + Unit overall + 2 services + Cluster overall)
- For "Cluster overall" which has only one status value, STATUS_0 = "healthy", STATUS_1 and STATUS_2 = "" (empty)

**States:**
- `Start` -> skip mapping header, match member mapping line (optional, for documentation)
- Match interface rows: `^\s*(\S+)\s+(up|down)\s+(up|down)\s+(up|down)` -> Record
- Match service rows with annotation: `^\s*(\S+)\s+\(monitor\s+on\)\s+(up|down)\s+(up|down)\s+(up|down)` -> Record
- Match "Unit overall": `^\s*Unit\s+overall\s+(\S+)\s+(\S+)\s+(\S+)` -> Record
- Match "Cluster overall": `^\s*Cluster\s+overall\s+(\S+)` -> Record

**Note:** Like load-monitor, this is NOT a cluster-exec command. No NODE field.

### Pattern 4: show_crypto_accelerator_statistics -- Per-Accelerator Records
**What:** Deeply nested hierarchical output with per-node blocks, each containing [Capability], [Global Statistics], and per-accelerator sections with sub-sections.
**Source data:** 413 lines, 3 nodes, 2 accelerators per node.

**Structure per node (137 lines):**
```
fp3140-N:***...
Crypto Accelerator Status
-------------------------
[Capability]        -- 6 fields
[Global Statistics]  -- 7 fields
[Accelerator 0]     -- Software engine, 9 sub-sections, NO Offloaded sections
[Accelerator 1]     -- Hardware engine, 11 sub-sections, HAS Offloaded Input/Output sections
```

**Key structural difference:** Accelerator 0 (software) has 9 sub-sections. Accelerator 1 (hardware) has 11 sub-sections (adds `[Offloaded Input statistics, Pipe 0]` and `[Offloaded Output statistics, Pipe 0]`).

**Design decision -- What to capture:**

The output has ~50 unique field names per accelerator when accounting for context (same field name in different sub-sections means different things). A fully flattened template would need 50+ Values per accelerator, which is unwieldy.

**Recommended approach: Per-accelerator records with key fields.**

Capture the most operationally useful fields per accelerator, organized by major category:

**Capability fields (per node, not per accelerator):**
- CAP_HW_CRYPTO, CAP_TLS_MODE, CAP_MODULAR, CAP_MAX_ACCEL, CAP_MAX_THROUGHPUT, CAP_MAX_CONNS

**Global fields (per node):**
- GLOBAL_ACTIVE_ACCEL, GLOBAL_NON_OP_ACCEL, GLOBAL_INPUT_PKTS, GLOBAL_INPUT_BYTES, GLOBAL_OUTPUT_PKTS, GLOBAL_OUTPUT_ERROR_PKTS, GLOBAL_OUTPUT_BYTES

**Per-accelerator fields:**
- ACCEL_ID (0 or 1), STATUS, SLOT, ACTIVE_TIME, TOTAL_TRANSFORMS, TOTAL_DROPPED
- INPUT_PKTS, INPUT_BYTES, DECRYPTED_PKTS, DECRYPTED_BYTES
- OUTPUT_PKTS, OUTPUT_BAD_PKTS, OUTPUT_BYTES, ENCRYPTED_PKTS, ENCRYPTED_BYTES
- DH_KEYS_GENERATED, DH_SECRETS_DERIVED
- RSA_KEYS_GENERATED, RSA_SIGNATURES, RSA_VERIFICATIONS, RSA_ENC_PKTS, RSA_ENC_BYTES, RSA_DEC_PKTS, RSA_DEC_BYTES
- ECDSA_KEYS_GENERATED, ECDSA_SIGNATURES, ECDSA_VERIFICATIONS
- EDDSA_KEYS_GENERATED, EDDSA_SIGNATURES, EDDSA_VERIFICATIONS
- SSL_OUTBOUND_RECORDS, SSL_INBOUND_RECORDS
- RNG_REQUESTS, RNG_FAILURES
- HMAC_REQUESTS

That's already ~35 fields per record. Add Offloaded stats for Accelerator 1:
- OFFLOAD_INPUT_PKTS, OFFLOAD_INPUT_BYTES, OFFLOAD_DEC_PKTS, OFFLOAD_DEC_BYTES
- OFFLOAD_OUTPUT_PKTS, OFFLOAD_OUTPUT_BYTES, OFFLOAD_ENC_PKTS, OFFLOAD_ENC_BYTES

Total: ~43 fields + NODE + ACCEL_ID = 45 Values.

**Alternative simplified approach:** Capture only Capability + Global + top-level accelerator stats (STATUS, SLOT, ACTIVE_TIME, TOTAL_TRANSFORMS, TOTAL_DROPPED, SSL totals). This reduces to ~20 fields but loses sub-section detail.

**Recommendation: Full capture.** The template is large but straightforward -- it's repetitive key-value parsing with state transitions on `[Section]` headers. TextFSM handles this fine. The Filldown pattern keeps Capability and Global fields on each accelerator record.

**Multi-state FSM design:**
- State `Start` -- match cluster header, transition states on section headers
- State `Capability` -- match 6 capability key-value lines
- State `GlobalStats` -- match 7 global key-value lines
- State `Accelerator` -- match accelerator header (capture ACCEL_ID), then sub-states for each sub-section
- Use Filldown for NODE, all Capability fields, all Global fields
- Value Required ACCEL_ID -- ensures records only emit on accelerator data
- Record on last field of last sub-section (HMAC_REQUESTS)

**Expected records:** 6 (3 nodes x 2 accelerators)

**Handling structural differences:** Accelerator 0 has no Offloaded sections. Those fields stay empty ("") for Accelerator 0 records. The state machine must handle transitioning from `[Output statistics]` to either `[Offloaded Input statistics, Pipe 0]` (Accel 1) or `[Diffie-Hellman statistics]` (Accel 0). Use the section header match to determine the transition.

### Anti-Patterns to Avoid
- **Continue on cluster headers:** Causes Error catch-all to fire. Use direct match without Continue.
- **Hardcoding node names in regex:** Use `\S+?` not `fp3140-\d+`.
- **Transposition in TextFSM:** Don't try to emit multiple records per line for matrix format. Use wide format instead.
- **Single state for crypto stats:** The nested sections require multi-state FSM. A single-state approach would have ambiguous field matches (same field name in different sections).

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Matrix column parsing | Custom record-per-cell transposition | Wide format (STATUS_0, STATUS_1, STATUS_2) | TextFSM can't easily emit multiple records per input line |
| Unit ID-to-name mapping | TextFSM-based lookup/join | Capture UNIT_ID, let consumer join | TextFSM has no associative array capability |
| Route table parsing | New route regex from scratch | Standard Cisco route table regex patterns | Well-known format, even though empty here |

## Common Pitfalls

### Pitfall 1: Empty Routing Tables Producing Spurious Records
**What goes wrong:** Template emits records from legend lines, "Gateway of last resort" line, or blank lines.
**Why it happens:** Without `Value Required`, any Record transition emits a record even if data fields are empty.
**How to avoid:** Use `Value Required NETWORK` -- only emit when an actual route line is matched.
**Warning signs:** Non-zero record count when routing tables are empty.

### Pitfall 2: Filldown INTERVAL Not Resetting Between Sections
**What goes wrong:** All 6 records get the same INTERVAL value (the last one matched).
**Why it happens:** Filldown retains value until next match. If the "Average" section header isn't matched, INTERVAL stays "Last".
**How to avoid:** Match both section headers precisely. Verify fixture has 3 "Last" and 3 "Average" records.

### Pitfall 3: Health Matrix Column Alignment
**What goes wrong:** STATUS_0/1/2 capture wrong values because column widths vary.
**Why it happens:** The matrix uses whitespace alignment, not fixed columns. "healthy" is 7 chars vs "up" is 2 chars.
**How to avoid:** Use `\s+` between captures, not fixed-width patterns. Test with both "up" and "healthy" values.

### Pitfall 4: Crypto Accelerator Section Ambiguity
**What goes wrong:** [Input statistics] under Accelerator 0 captures values meant for Accelerator 1's [Input statistics].
**Why it happens:** Same section name appears multiple times per node (once per accelerator).
**How to avoid:** Multi-state FSM where each accelerator block has its own state context. When a new `[Accelerator N]` header is matched, Record the previous accelerator and reset fields.

### Pitfall 5: Crypto Accelerator "Total dropped packets" Outside Section
**What goes wrong:** The line `Total dropped packets: 0` appears both inside `[Accelerator N]` (top-level) and after `[Offloaded Output statistics, Pipe 0]` (mid-section). The mid-section occurrence is NOT inside a `[...]` header.
**Why it happens:** It's a bare key-value line between sub-sections.
**How to avoid:** Capture `Total dropped packets` at the accelerator level (TOTAL_DROPPED) during accelerator top-level state. The mid-section one can be ignored or captured separately as OFFLOAD_TOTAL_DROPPED.

### Pitfall 6: Hyphenated Command Name in Filenames
**What goes wrong:** Using `show_cluster_info_load_monitor` (underscores) instead of `show_cluster_info_load-monitor` (hyphen).
**Why it happens:** Natural tendency to normalize to underscores.
**How to avoid:** CLI command is `load-monitor` -- preserve hyphen per Phase 5 learning. Same for filename and fixture directory.

### Pitfall 7: Cluster Info Commands Are Not Cluster-Exec
**What goes wrong:** Adding NODE field and cluster header rules to load-monitor and health templates.
**Why it happens:** Assumption that all cluster commands use `cluster exec` prefix.
**How to avoid:** Check YAML key: `show cluster info load-monitor` and `show cluster info health` have NO `cluster exec` prefix. They are native cluster commands that produce their own format. No NODE field needed.

## Code Examples

### show_route Template (zero-record case)
```textfsm
Value Filldown NODE (\S+?)
Value Required NETWORK (\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})
Value PROTOCOL ([A-Z]\S*)
Value TYPE (\d*)
Value MASK (\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})
Value DISTANCE (\d+)
Value METRIC (\d+)
Value NEXT_HOP (\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})
Value INTERFACE (\S+)

Start
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,}
  ^${PROTOCOL}${TYPE}\s+${NETWORK}\s+${MASK}\s+\[${DISTANCE}/${METRIC}\]\s+via\s+${NEXT_HOP}(?:,\s+\S+,\s+${INTERFACE})? -> Record
  ^${PROTOCOL}${TYPE}\s+${NETWORK}\s+${MASK}\s+is\s+directly\s+connected,\s+${INTERFACE} -> Record
  ^\s*$$
  ^Codes: -> Start
  ^\s+\S -> Start
  ^Gateway -> Start
```

### show_cluster_info_load-monitor Template
```textfsm
Value Filldown INTERVAL (\S+)
Value Required UNIT_ID (\d+)
Value CONNECTIONS (\d+)
Value BUFFER_DROPS (\d+)
Value MEMORY_USAGE (\d+)
Value CPU_USAGE (\d+)

Start
  ^ID\s+Unit\s+Name -> UnitMapping
  ^\s*$$
  ^. -> Error

UnitMapping
  ^\s*\d+\s+\S+
  ^Information\s+from -> ColumnHeader
  ^\s*$$
  ^. -> Error

ColumnHeader
  ^Unit\s+Connections -> MetricData
  ^Last\s+interval:
  ^\s*$$
  ^. -> Error

MetricData
  ^Last\s+interval: -> SetLast
  ^Average\s+of\s+last\s+30\s+intervals: -> SetAverage
  ^\s+${UNIT_ID}\s+${CONNECTIONS}\s+${BUFFER_DROPS}\s+${MEMORY_USAGE}\s+${CPU_USAGE}\s*$$ -> Record
  ^\s*$$
  ^. -> Error

SetLast
  ^Unit\s+Connections -> MetricData
  ^\s+${UNIT_ID}\s+${CONNECTIONS}\s+${BUFFER_DROPS}\s+${MEMORY_USAGE}\s+${CPU_USAGE}\s*$$ -> Record
  ^\s*$$
  ^. -> Error

SetAverage
  ^\s+${UNIT_ID}\s+${CONNECTIONS}\s+${BUFFER_DROPS}\s+${MEMORY_USAGE}\s+${CPU_USAGE}\s*$$ -> Record
  ^\s*$$
  ^. -> Error
```

Wait -- INTERVAL is Filldown but never gets set in the above. Let me reconsider. TextFSM sets Filldown values when they match in a rule. The state name can encode the interval. But Filldown needs to be captured via regex in the input line.

Better approach -- use the interval header line to set INTERVAL directly:
```textfsm
Value Filldown INTERVAL (\S+.*)
Value Required UNIT_ID (\d+)
Value CONNECTIONS (\d+)
Value BUFFER_DROPS (\d+)
Value MEMORY_USAGE (\d+)
Value CPU_USAGE (\d+)

Start
  ^ID\s+Unit\s+Name -> UnitMapping
  ^\s*$$
  ^. -> Error

UnitMapping
  ^\s*\d+\s+\S+
  ^Information -> MetricData
  ^\s*$$
  ^. -> Error

MetricData
  ^(Last\s+interval): -> Continue.Record
  ^(Average\s+of\s+last\s+30\s+intervals):
  ^${INTERVAL}:\s*$$
  ^Unit\s+Connections
  ^\s+${UNIT_ID}\s+${CONNECTIONS}\s+${BUFFER_DROPS}\s+${MEMORY_USAGE}\s+${CPU_USAGE}\s*$$ -> Record
  ^\s*$$
  ^. -> Error
```

Actually, the Continue.Record approach on interval headers would produce a spurious record. Instead, use explicit matches:

```textfsm
Value Filldown INTERVAL (\S+.*)

Start
  ...
  ^Last\s+interval: -> SetIntervalLast
  ^Average\s+of\s+last\s+30\s+intervals: -> SetIntervalAvg

# These states exist just to set INTERVAL via their rules, then fall through
```

The cleanest pattern is actually to match the header text and capture INTERVAL directly from it. The exact implementation will be refined during planning, but the key insight is: **use two explicit states or a regex capture on the interval header lines to set the Filldown INTERVAL value**.

### show_cluster_info_health Template (wide format)
```textfsm
Value Filldown SECTION (\S+)
Value Required NAME (\S+\S*)
Value MONITOR (\(monitor\s+\w+\))
Value STATUS_0 (\S+)
Value STATUS_1 (\S+)
Value STATUS_2 (\S+)

Start
  ^Member\s+ID\s+to\s+name\s+mapping: -> Mapping
  ^\s*$$
  ^. -> Error

Mapping
  ^\s*\d+\s+-\s+\S+ -> Continue
  ^\s*$$ -> InterfaceHealth
  ^. -> Error

InterfaceHealth
  ^\s+0\s+1\s+2\s*$$
  ^(\S+)\s+(up|down)\s+(up|down)\s+(up|down) -> Continue
  ^${NAME}\s+${STATUS_0}\s+${STATUS_1}\s+${STATUS_2}\s*$$ -> Record
  ^Unit\s+overall -> UnitOverall
  ^\s*$$ -> InterfaceHealth
  ^. -> Error

UnitOverall
  ^Unit\s+overall\s+${STATUS_0}\s+${STATUS_1}\s+${STATUS_2} -> Record
  ^Service\s+health\s+status: -> ServiceHealth
  ^\s*$$
  ^. -> Error

ServiceHealth
  ^\s+0\s+1\s+2\s*$$
  ^(\S+)\s+\(monitor -> Continue
  ^${NAME}\s+${MONITOR}\s+${STATUS_0}\s+${STATUS_1}\s+${STATUS_2}\s*$$ -> Record
  ^Cluster\s+overall\s+${STATUS_0} -> Record
  ^\s*$$
  ^. -> Error
```

Note: The exact regex patterns need careful testing. The NAME field for interfaces like "Management1/1" includes a slash. Service names like "diskstatus" have "(monitor on)" annotations that need separate capture or inclusion in NAME.

### show_crypto_accelerator_statistics Template (skeleton)
```textfsm
Value Filldown NODE (\S+?)
Value Filldown CAP_HW_CRYPTO (\S+)
Value Filldown CAP_TLS_MODE (\S+)
Value Filldown CAP_MAX_ACCEL (\d+)
Value Filldown CAP_MAX_THROUGHPUT (\d+)
Value Filldown CAP_MAX_CONNS (\d+)
Value Filldown GLOBAL_ACTIVE_ACCEL (\d+)
Value Filldown GLOBAL_NON_OP_ACCEL (\d+)
Value Filldown GLOBAL_INPUT_PKTS (\d+)
Value Filldown GLOBAL_INPUT_BYTES (\d+)
Value Filldown GLOBAL_OUTPUT_PKTS (\d+)
Value Filldown GLOBAL_OUTPUT_ERROR_PKTS (\d+)
Value Filldown GLOBAL_OUTPUT_BYTES (\d+)
Value Required ACCEL_ID (\d+)
Value STATUS (\S+)
Value SLOT (\d+)
Value ACTIVE_TIME (\d+)
Value TOTAL_TRANSFORMS (\d+)
Value TOTAL_DROPPED (\d+)
Value INPUT_PKTS (\d+)
Value INPUT_BYTES (\d+)
Value DECRYPTED_PKTS (\d+)
Value DECRYPTED_BYTES (\d+)
Value OUTPUT_PKTS (\d+)
Value OUTPUT_BAD_PKTS (\d+)
Value OUTPUT_BYTES (\d+)
Value ENCRYPTED_PKTS (\d+)
Value ENCRYPTED_BYTES (\d+)
Value DH_KEYS_GEN (\d+)
Value DH_SECRETS (\d+)
Value RSA_KEYS_GEN (\d+)
Value RSA_SIGS (\d+)
Value RSA_VERIFS (\d+)
Value RSA_ENC_PKTS (\d+)
Value RSA_ENC_BYTES (\d+)
Value RSA_DEC_PKTS (\d+)
Value RSA_DEC_BYTES (\d+)
Value ECDSA_KEYS_GEN (\d+)
Value ECDSA_SIGS (\d+)
Value ECDSA_VERIFS (\d+)
Value EDDSA_KEYS_GEN (\d+)
Value EDDSA_SIGS (\d+)
Value EDDSA_VERIFS (\d+)
Value SSL_OUTBOUND (\d+)
Value SSL_INBOUND (\d+)
Value RNG_REQUESTS (\d+)
Value RNG_FAILURES (\d+)
Value HMAC_REQUESTS (\d+)

Start
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,}
  ^Crypto\s+Accelerator\s+Status
  ^-+
  ^\[Capability\] -> Capability
  ^\s*$$
  ^. -> Error

Capability
  ^\s+Supports\s+hardware\s+crypto:\s+${CAP_HW_CRYPTO}
  ^\s+Supported\s+TLS\s+Offload\s+Mode:\s+${CAP_TLS_MODE}
  ^\s+Max\s+accelerators:\s+${CAP_MAX_ACCEL}
  ^\s+Max\s+crypto\s+throughput:\s+${CAP_MAX_THROUGHPUT}
  ^\s+Max\s+crypto\s+connections:\s+${CAP_MAX_CONNS}
  ^\s+Supports\s+modular
  ^\[Global\s+Statistics\] -> GlobalStats
  ^\s*$$
  ^. -> Error

GlobalStats
  ^\s+Number\s+of\s+active\s+accelerators:\s+${GLOBAL_ACTIVE_ACCEL}
  ^\s+Number\s+of\s+non-operational\s+accelerators:\s+${GLOBAL_NON_OP_ACCEL}
  ^\s+Input\s+packets:\s+${GLOBAL_INPUT_PKTS}
  ^\s+Input\s+bytes:\s+${GLOBAL_INPUT_BYTES}
  ^\s+Output\s+packets:\s+${GLOBAL_OUTPUT_PKTS}
  ^\s+Output\s+error\s+packets:\s+${GLOBAL_OUTPUT_ERROR_PKTS}
  ^\s+Output\s+bytes:\s+${GLOBAL_OUTPUT_BYTES}
  ^\[Accelerator\s+${ACCEL_ID}\] -> AccelTop
  ^\s*$$
  ^. -> Error

AccelTop
  ^\s+Status:\s+${STATUS}
  ^\s+Slot:\s+${SLOT}
  ^\s+Active\s+time:\s+${ACTIVE_TIME}
  ^\s+Total\s+crypto\s+transforms:\s+${TOTAL_TRANSFORMS}
  ^\s+Total\s+dropped\s+packets:\s+${TOTAL_DROPPED}
  ^\s+Software\s+crypto
  ^\s+Encryption\s+hardware
  ^\s+AE\s+microcode
  ^\s+SE\s+SSL\s+microcode
  ^\[Input\s+statistics\] -> AccelInput
  ^\s*$$
  ^. -> Error

# ... additional states for each sub-section ...
# Final state transitions: [HMAC statistics] -> Record, then check for next [Accelerator] or next node
```

The full template will have approximately 10-12 states. Each sub-section state captures its fields and transitions to the next sub-section. The key is that after the last sub-section (HMAC), the template emits a Record and transitions back to look for either another `[Accelerator N]` or a new node header.

## Index Entry Ordering

Current index has 16 cisco_ftd entries. Adding 4 new entries requires inserting at the correct positions (longest filename first). New entries marked with asterisks:

| Position | Template Filename | Length |
|----------|-------------------|--------|
| 1 | cisco_ftd_show_cluster_info_packet-distribution | 47 |
| **2** | **cisco_ftd_show_crypto_accelerator_statistics** | **44** |
| **3** | **cisco_ftd_show_cluster_info_load-monitor** | **40** |
| 4 | cisco_ftd_show_snort_tls-offload_tracker | 40 |
| 5 | cisco_ftd_show_crypto_accelerator_usage | 39 |
| 6 | cisco_ftd_show_vpn-sessiondb_anyconnect | 39 |
| 7 | cisco_ftd_show_cluster_resource_usage | 37 |
| 8 | cisco_ftd_show_asp_inspect-dp_snort | 35 |
| **9** | **cisco_ftd_show_cluster_info_health** | **34** |
| 10 | cisco_ftd_show_cluster_conn_count | 33 |
| 11 | cisco_ftd_show_cluster_cpu_usage | 32 |
| 12 | cisco_ftd_show_snort_statistics | 31 |
| 13 | cisco_ftd_show_cluster_memory | 29 |
| 14 | cisco_ftd_show_traffic_drop | 27 |
| 15 | cisco_ftd_show_interface | 24 |
| 16 | cisco_ftd_show_asp_drop | 23 |
| 17 | cisco_ftd_show_cpu_core | 23 |
| 18 | cisco_ftd_show_version | 22 |
| **19** | **cisco_ftd_show_route** | **20** |
| 20 | cisco_ftd_show_time | 19 |

**Index regex patterns for new entries:**
- `show_route`: `(?:cl[[uster]]\s+e[[xec]]\s+)?sh[[ow]] ro[[ute]]`
- `show_cluster_info_load-monitor`: `sh[[ow]] cl[[uster]] i[[nfo]] l[[oad-monitor]]`
- `show_cluster_info_health`: `sh[[ow]] cl[[uster]] i[[nfo]] h[[ealth]]`
- `show_crypto_accelerator_statistics`: `(?:cl[[uster]]\s+e[[xec]]\s+)?sh[[ow]] cry[[pto]] ac[[celerator]] s[[tatistics]]`

Note: `show route` uses `cluster exec` prefix in YAML key, so needs optional cluster exec regex. `show cluster info load-monitor` and `show cluster info health` do NOT use cluster exec prefix.

## Record Count Summary

| Template | Expected Records | Rationale |
|----------|-----------------|-----------|
| show_route | 0 | All 3 routing tables empty |
| show_cluster_info_load-monitor | 6 | 3 units x 2 intervals |
| show_cluster_info_health | 8 | 4 interfaces + 1 unit overall + 2 services + 1 cluster overall |
| show_crypto_accelerator_statistics | 6 | 3 nodes x 2 accelerators |
| **Total** | **20** | |

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest 8.x |
| Config file | pyproject.toml |
| Quick run command | `pytest tests/cisco_ftd/ -q --tb=short` |
| Full suite command | `pytest tests/ -q --tb=short --ignore=tests/test_tasks.py --ignore=tests/test_development_scripts.py` |

### Phase Requirements -> Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| FTD-16 | show_route parses empty routing tables | unit | `pytest tests/cisco_ftd/show_route/ -x` | Wave 0 |
| FTD-17 | show_cluster_info_load-monitor parses interval tables | unit | `pytest tests/cisco_ftd/show_cluster_info_load-monitor/ -x` | Wave 0 |
| FTD-18 | show_cluster_info_health parses matrix format | unit | `pytest tests/cisco_ftd/show_cluster_info_health/ -x` | Wave 0 |
| FTD-19 | show_crypto_accelerator_statistics parses nested hierarchy | unit | `pytest tests/cisco_ftd/show_crypto_accelerator_statistics/ -x` | Wave 0 |

### Sampling Rate
- **Per task commit:** `pytest tests/cisco_ftd/ -q --tb=short`
- **Per wave merge:** `pytest tests/ -q --tb=short --ignore=tests/test_tasks.py --ignore=tests/test_development_scripts.py`
- **Phase gate:** Full suite green before verification

### Wave 0 Gaps
- [ ] `tests/cisco_ftd/show_route/` -- fixture directory + .raw/.yml pair
- [ ] `tests/cisco_ftd/show_cluster_info_load-monitor/` -- fixture directory + .raw/.yml pair
- [ ] `tests/cisco_ftd/show_cluster_info_health/` -- fixture directory + .raw/.yml pair
- [ ] `tests/cisco_ftd/show_crypto_accelerator_statistics/` -- fixture directory + .raw/.yml pair
- Framework install: Already installed. 4823 tests currently passing.

## Plan Grouping Recommendation

**Plan 1: show_route + show_cluster_info_load-monitor + show_cluster_info_health** (3 templates)
- Rationale: These three are moderate complexity with small output (42 + 15 + 16 = 73 lines total). Show_route is trivial (zero records). Load-monitor is clean tabular. Health is the most creative but small.
- Expected: 14 records total (0 + 6 + 8)
- Estimated duration: 5-7 min

**Plan 2: show_crypto_accelerator_statistics** (1 template)
- Rationale: 413 lines, 45+ Values, 10-12 states. Most complex template in the entire milestone. Deserves isolated focus and testing.
- Expected: 6 records
- Estimated duration: 5-8 min

## Sources

### Primary (HIGH confidence)
- `/Users/phagen/src/get-asa-stats/ftd_device_responses.yaml` -- actual FTD device output for all 4 commands
- Existing cisco_ftd templates (16 in index) -- proven patterns from Phases 4-6
- Phase 5 and 6 summary documents -- established conventions and lessons learned

### Secondary (MEDIUM confidence)
- PITFALLS.md research document -- P3.1 (crypto stats size), P3.2 (health matrix), P3.3 (interval sections), P2.5 (empty routes)
- ARCHITECTURE.md recommendations for Filldown patterns

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- no new libraries, reuses existing infrastructure
- Architecture: HIGH -- all 4 command outputs fully analyzed line-by-line from actual device data
- Pitfalls: HIGH -- based on actual data analysis and Phases 4-6 experience

**Research date:** 2026-03-18
**Valid until:** 2026-04-18 (stable -- TextFSM and device output don't change)
