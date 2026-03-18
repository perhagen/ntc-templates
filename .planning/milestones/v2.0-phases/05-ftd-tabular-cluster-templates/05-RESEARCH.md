# Phase 5: FTD Tabular Cluster Templates - Research

**Researched:** 2026-03-18
**Domain:** TextFSM templates for 6 FTD commands with tabular multi-row output per cluster node
**Confidence:** HIGH

## Summary

Phase 5 delivers six TextFSM templates for FTD commands that produce tabular or multi-row output per cluster node. These templates build directly on the cluster-aware patterns established in Phase 4 (Filldown NODE, standard cluster header regex, summary+per-node pattern). Five of the six commands use `cluster exec` prefix (handled via index regex); one (`show cluster info packet-distribution`) is a cluster-native command without the prefix.

The six templates span three output paradigms: (1) tabular rows per node (cpu core, resource usage, packet-distribution), (2) row-based with Filldown section grouping (asp drop), (3) key-value per node flattened into a single record (snort tls-offload tracker), and (4) inline stats with varying field counts (cluster conn count). All have direct v1.0 ASA precedent or clear TextFSM solutions, making this a medium-complexity phase.

**Primary recommendation:** Group into 2 plans -- first plan handles the 4 simpler tabular templates (cpu core, asp drop, resource usage, packet-distribution), second plan handles the 2 structurally distinct templates (snort tls-offload tracker, cluster conn count) plus full suite validation.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- Standard cluster header: `^\s*(\S+?)(?:\(LOCAL\))?:\*{5,}` with `Value Filldown NODE`
- Summary blocks: capture as NODE="Cluster" using `^Usage\s+Summary\s+In\s+${NODE}:\*+`
- No `-> Continue` on header rules (causes Error catch-all to fire)
- Non-greedy `\S+?` for NODE to strip (LOCAL) suffix
- "cluster exec" dropped from template names (handled via index regex)
- show cpu core: Reuses ASA show_cpu_core pattern but adds Filldown NODE; 28 cores x 3 nodes = 84 records; Fields: NODE, CORE, CPU_5SEC, CPU_1MIN, CPU_5MIN
- show asp drop: Follows v1.0 ASA show_asp_drop row-based design; Adds Filldown NODE; Fields: NODE, SECTION, NAME, SHORT_NAME, COUNT; Empty sections must not produce records -- use `Value Required NAME`
- show cluster resource usage: Summary + per-node pattern; Fields: NODE, RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT; Must handle N/A and "unlimited" as valid values
- show cluster info packet-distribution: No cluster exec prefix -- cluster-native command; Fields: UNIT, TOTAL_RCVD, FWD, LOCALLY_PROCESSED
- show snort tls-offload tracker: Standard cluster headers followed by key-value pairs; ~14 counter fields per node
- show cluster conn count: Summary line + per-node lines with different formats; Summary lacks "most used" fields; Use optional groups or separate regex patterns

### Claude's Discretion
- Exact Value field names and regex patterns
- Number and grouping of plans within this phase
- Index abbreviation syntax choices
- Whether to use one plan per template or group templates

### Deferred Ideas (OUT OF SCOPE)
None -- discussion stayed within phase scope
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| FTD-06 | show cpu core with NODE, CORE, CPU_5SEC, CPU_1MIN, CPU_5MIN (28 cores x 3 nodes) | Adapt ASA show_cpu_core + Filldown NODE; FTD format uses `Core N  X.X%  X.X%  X.X%` tabular layout |
| FTD-07 | show asp drop with NODE, SECTION, NAME, SHORT_NAME, COUNT (row-based Filldown) | Adapt ASA show_asp_drop + Filldown NODE; identical section/drop-reason structure |
| FTD-08 | show cluster resource usage with NODE, RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT | Adapt ASA show_resource_usage + Filldown NODE + summary header; N/A and unlimited values |
| FTD-09 | show cluster info packet-distribution with UNIT, TOTAL_RCVD, FWD, LOCALLY_PROCESSED | Simple 3-column table, no cluster exec prefix, no NODE Filldown needed |
| FTD-10 | show snort tls-offload tracker with NODE + 14 counter fields | Key-value per node; 14 Values flattened into one record per node |
| FTD-11 | show cluster conn count with NODE + connection count fields | Summary+per-node with differing formats; optional MOST_USED fields |
</phase_requirements>

## Standard Stack

No new dependencies. Uses existing stack from Phase 4:

| Library | Purpose | Status |
|---------|---------|--------|
| TextFSM | Template parsing engine | Already installed |
| pytest | Test execution | Already installed |
| ntc-templates test framework | Index ordering, fixture validation | Already in place |

## Architecture Patterns

### Template File Naming
```
ntc_templates/templates/cisco_ftd_show_{command_with_underscores}.textfsm
```

### Test Fixture Layout
```
tests/cisco_ftd/show_{command}/
  cisco_ftd_show_{command}.raw    # Raw CLI output
  cisco_ftd_show_{command}.yml    # Expected parsed records
```

### Pattern 1: Tabular Multi-Row Per-Node (show cpu core)
**What:** Standard cluster header + tabular data rows with Record per row
**FTD output format:**
```
fp3140-1(LOCAL):******************************************************
Core              5 sec  1 min  5 min
Core 0            14.2%   1.7%   0.4%
Core 1            18.0%   2.0%   0.4%
```
**Template design:**
```
Value Filldown NODE (\S+?)
Value Required CORE (\d+)
Value CPU_5SEC ([\d.]+)
Value CPU_1MIN ([\d.]+)
Value CPU_5MIN ([\d.]+)

Start
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,}
  ^Core\s+${CORE}\s+${CPU_5SEC}%\s+${CPU_1MIN}%\s+${CPU_5MIN}% -> Record
  ^Core\s+5\s+sec
  ^\s*$$
  ^. -> Error
```
**Key differences from ASA:** ASA uses `Core N: CPU utilization for 5 seconds = X%; 1 minute: Y%; 5 minutes: Z%` single-line format. FTD uses columnar table with header row. The regex is simpler but the header line `Core  5 sec  1 min  5 min` must be skipped (not matched as a data row).
**Expected records:** 84 (28 cores x 3 nodes)

### Pattern 2: Row-Based with Filldown SECTION (show asp drop)
**What:** Cluster header + section headers + data rows, adapted from v1.0 ASA pattern
**FTD output format:**
```
fp3140-1(LOCAL):******************************************************

Frame drop:
  Dst MAC L2 Lookup Failed (dst-l2_lookup-fail)                               96
  FP L2 rule drop (l2_acl)                                                     1

Last clearing: 21:00:32 UTC May 31 2023 by enable_1

Flow drop:

Last clearing: 21:00:32 UTC May 31 2023 by enable_1
```
**Template design:**
```
Value Filldown NODE (\S+?)
Value Filldown SECTION (.+?)
Value Required NAME (.+?)
Value SHORT_NAME (\S+)
Value COUNT (\d+)

Start
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,}
  ^\s*(\S.+)\s+drop:\s*$$ -> Continue
  ^\s*${SECTION}\s+drop:\s*$$
  ^\s+${NAME}\s+\(${SHORT_NAME}\)\s+${COUNT}\s*$$ -> Record
  ^\s*Last\s+clearing:
  ^\s*$$
  ^. -> Error
```
**Critical note:** The ASA template uses `-> Continue` on the section header line to capture the section name. This is a *section header* Continue, not a *cluster header* Continue -- the section header matches two rules (generic capture + Filldown capture), so Continue is correct here. The prohibition on Continue applies only to cluster header lines.
**Empty sections:** "Flow drop:" has no data rows. `Value Required NAME` prevents empty records.
**Expected records:** 7 (3+2+2 across 3 nodes)

### Pattern 3: Summary+Per-Node Tabular (show cluster resource usage)
**What:** Summary header + resource table + per-node headers + resource tables
**FTD output format:**
```
Usage Summary In Cluster:*********************************************
Resource                 Current        Peak      Limit        Denied Context
memory                         0         N/A  unlimited             0 System

fp3140-1(LOCAL):******************************************************
Resource                 Current        Peak      Limit        Denied Context
Conns                        131         146   10000000             0 System
```
**Template design:**
```
Value Filldown NODE (\S+?)
Value Required RESOURCE (.+?)
Value CURRENT (\d+)
Value PEAK (\S+)
Value LIMIT (\S+)
Value DENIED (\d+)
Value CONTEXT (\S+)

Start
  ^Usage\s+Summary\s+In\s+${NODE}:\*+
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,}
  ^Resource\s+Current\s+Peak\s+Limit\s+Denied\s+Context
  ^${RESOURCE}\s+${CURRENT}\s+${PEAK}\s+${LIMIT}\s+${DENIED}\s+${CONTEXT}\s*$$ -> Record
  ^\s*$$
  ^. -> Error
```
**Key differences from ASA:** ASA uses a state transition on table header. FTD version stays in Start state because the table header repeats after each cluster/node header. PEAK uses `\S+` to match both numeric values and "N/A". LIMIT uses `\S+` to match both numeric values and "unlimited".
**Expected records:** 34 (16 summary + 6+6+6 per-node)

### Pattern 4: Simple Table Without Cluster Exec (show cluster info packet-distribution)
**What:** Single table with unit names, no cluster exec prefix, no Filldown NODE needed
**FTD output format:**
```
Unit            Total Rcvd (pkt/sec)    Fwd (pkt/sec)   Locally Processed (%)
fp3140-1            2                   0                   100

fp3140-2            392                 309                 21

fp3140-3            2                   0                   100
```
**Template design:**
```
Value Required UNIT (\S+)
Value TOTAL_RCVD (\d+)
Value FWD (\d+)
Value LOCALLY_PROCESSED (\d+)

Start
  ^Unit\s+Total\s+Rcvd
  ^${UNIT}\s+${TOTAL_RCVD}\s+${FWD}\s+${LOCALLY_PROCESSED}\s*$$ -> Record
  ^\s*$$
  ^. -> Error
```
**No NODE field:** This command is cluster-native and outputs unit names directly in the table. UNIT serves the same purpose as NODE.
**No cluster exec prefix:** Index regex does NOT include the `(?:cl[[uster]]\s+e[[xec]]\s+)?` optional prefix.
**Expected records:** 3

### Pattern 5: Key-Value Per-Node Flattened (show snort tls-offload tracker)
**What:** Standard cluster headers followed by 14 key-value lines per node, flattened into one record per node
**FTD output format:**
```
fp3140-1(LOCAL):******************************************************
TOTAL_CONNECTION                 13406
TOTAL_RSA_KEY_EXCHANGE_2K        13405
...
CPS_COMPLETED                    1246
```
**Template design:**
```
Value Filldown NODE (\S+?)
Value TOTAL_CONNECTION (\d+)
Value TOTAL_RSA_KEY_EXCHANGE_2K (\d+)
Value TOTAL_CIPHER_SUITE_ENCR_AES (\d+)
Value TOTAL_CIPHER_SUITE_HASH_SHA1 (\d+)
Value TOTAL_CKE_PMS_DECRYPTED (\d+)
Value TOTAL_RECORD_DECRYPTED (\d+)
Value TOTAL_RECORD_ENCRYPTED (\d+)
Value TOTAL_CONNECTION_W_DUR (\d+)
Value AVG_CONNECTION_DURATION (\d+)
Value AVG_HANDSHAKE_TIME (\d+)
Value AVG_CKE_PMS_DECRYPT_TIME (\d+)
Value CONCURRENT_CONNECTION (\d+)
Value CPS_ATTEMPTED (\d+)
Value Required CPS_COMPLETED (\d+)

Start
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,}
  ^TOTAL_CONNECTION\s+${TOTAL_CONNECTION}
  ^TOTAL_RSA_KEY_EXCHANGE_2K\s+${TOTAL_RSA_KEY_EXCHANGE_2K}
  ^TOTAL_CIPHER_SUITE_ENCR_AES\s+${TOTAL_CIPHER_SUITE_ENCR_AES}
  ^TOTAL_CIPHER_SUITE_HASH_SHA1\s+${TOTAL_CIPHER_SUITE_HASH_SHA1}
  ^TOTAL_CKE_PMS_DECRYPTED\s+${TOTAL_CKE_PMS_DECRYPTED}
  ^TOTAL_RECORD_DECRYPTED\s+${TOTAL_RECORD_DECRYPTED}
  ^TOTAL_RECORD_ENCRYPTED\s+${TOTAL_RECORD_ENCRYPTED}
  ^TOTAL_CONNECTION_W_DUR\s+.+\s+${TOTAL_CONNECTION_W_DUR}
  ^AVG_CONNECTION_DURATION\s+\(ms\)\s+${AVG_CONNECTION_DURATION}
  ^AVG_HANDSHAKE_TIME\s+\(ms\)\s+${AVG_HANDSHAKE_TIME}
  ^AVG_CKE_PMS_DECRYPT_TIME\s+\(us\)\s+${AVG_CKE_PMS_DECRYPT_TIME}
  ^CONCURRENT_CONNECTION\s+${CONCURRENT_CONNECTION}
  ^CPS_ATTEMPTED\s+${CPS_ATTEMPTED}
  ^CPS_COMPLETED\s+${CPS_COMPLETED} -> Record
  ^\s*$$
  ^. -> Error
```
**Key challenge:** The `TOTAL_CONNECTION_W_DUR (<0.5s)` line contains parentheses and angle brackets in its label. The regex must match the label with these characters, capturing only the numeric value. Use `\s+.+\s+` to skip the `(<0.5s)` annotation. Similarly, AVG lines have `(ms)` or `(us)` unit annotations that must be matched but not captured.
**Record trigger:** `CPS_COMPLETED` is the last field per node, so Record fires there. `Value Required CPS_COMPLETED` prevents empty records.
**Expected records:** 3 (one per node)

### Pattern 6: Summary+Per-Node with Varying Fields (show cluster conn count)
**What:** Summary line with fewer fields, per-node lines with additional "most used" fields
**FTD output format:**
```
Usage Summary In Cluster:*********************************************
421 in use, fwd connection 668 in use, dir connection 1344 in use, centralized connection 0 in use (Cluster-wide aggregated)

fp3140-1(LOCAL):******************************************************
146 in use, 147 most used, fwd connection 215 in use, 1990 most used, dir connection 408 in use, 3561 most used, centralized connection 0 in use, 7 most used
```
**Template design:**
```
Value Filldown NODE (\S+?)
Value Required IN_USE (\d+)
Value MOST_USED (\d+)
Value FWD_IN_USE (\d+)
Value FWD_MOST_USED (\d+)
Value DIR_IN_USE (\d+)
Value DIR_MOST_USED (\d+)
Value CENTRALIZED_IN_USE (\d+)
Value CENTRALIZED_MOST_USED (\d+)

Start
  ^Usage\s+Summary\s+In\s+${NODE}:\*+
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,}
  ^${IN_USE}\s+in\s+use,\s+${MOST_USED}\s+most\s+used,\s+fwd\s+connection\s+${FWD_IN_USE}\s+in\s+use,\s+${FWD_MOST_USED}\s+most\s+used,\s+dir\s+connection\s+${DIR_IN_USE}\s+in\s+use,\s+${DIR_MOST_USED}\s+most\s+used,\s+centralized\s+connection\s+${CENTRALIZED_IN_USE}\s+in\s+use,\s+${CENTRALIZED_MOST_USED}\s+most\s+used -> Record
  ^${IN_USE}\s+in\s+use,\s+fwd\s+connection\s+${FWD_IN_USE}\s+in\s+use,\s+dir\s+connection\s+${DIR_IN_USE}\s+in\s+use,\s+centralized\s+connection\s+${CENTRALIZED_IN_USE}\s+in\s+use -> Record
  ^\s*$$
  ^. -> Error
```
**Key challenge:** Two distinct line formats. Per-node lines include `most used` values between each `in use` value. Summary line omits all `most used` fields and appends `(Cluster-wide aggregated)`. The per-node regex must match first (more specific), then the summary regex catches the shorter format. MOST_USED fields will be empty string for the summary record.
**Expected records:** 4 (1 summary + 3 per-node)

### Anti-Patterns to Avoid
- **Using `-> Continue` on cluster header lines:** Causes Error catch-all to fire. Use only on section-type sub-headers (like asp drop section names).
- **Greedy NODE capture `(\S+)`:** Captures `fp3140-1(LOCAL)` instead of `fp3140-1`. Always use `(\S+?)`.
- **Adding index entries without corresponding fixtures:** Test framework auto-discovers and fails. Add all three artifacts together.
- **Numeric-only PEAK/LIMIT regex `(\d+)` for resource usage:** Fails on N/A and unlimited. Use `(\S+)`.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Section grouping in asp drop | Custom state machine | `Value Filldown SECTION` + `-> Continue` on section header | Proven v1.0 pattern, handles empty sections |
| N/A value handling in resource usage | Type conversion or conditional | `\S+` regex that accepts any non-whitespace | TextFSM captures everything as strings anyway |
| Summary vs per-node differentiation | Separate templates | Summary header sets NODE="Cluster", same template handles both | Established Phase 4 pattern |

## Common Pitfalls

### Pitfall 1: Empty ASP Drop Sections
**What goes wrong:** "Flow drop:" header with no data lines produces empty records
**Why it happens:** Filldown SECTION gets set but no NAME/SHORT_NAME/COUNT captured
**How to avoid:** `Value Required NAME` -- records without NAME are discarded
**Warning signs:** Extra empty records in YAML fixture with only NODE and SECTION populated

### Pitfall 2: Resource Usage N/A and unlimited Values
**What goes wrong:** PEAK regex `(\d+)` fails to match "N/A", LIMIT regex fails on "unlimited"
**Why it happens:** Assuming all values are numeric
**How to avoid:** Use `(\S+)` for PEAK and LIMIT Values
**Warning signs:** Missing records for summary rows that have N/A values

### Pitfall 3: CPU Core Header vs Data Row
**What goes wrong:** Header line `Core  5 sec  1 min  5 min` matches the data regex
**Why it happens:** Both start with "Core" followed by text
**How to avoid:** Data regex requires `Core\s+\d+` (core number is a digit), header has "5 sec" (not a valid core number)
**Warning signs:** Extra record with CORE="5" from the header line

### Pitfall 4: TLS Offload TOTAL_CONNECTION_W_DUR Label
**What goes wrong:** Regex fails on `TOTAL_CONNECTION_W_DUR (<0.5s)   13334` because of parentheses and angle bracket
**Why it happens:** Literal regex match assumes simple `KEY  VALUE` format
**How to avoid:** Use `^TOTAL_CONNECTION_W_DUR\s+.+\s+${TOTAL_CONNECTION_W_DUR}` to skip the annotation
**Warning signs:** Error catch-all fires on this line, template produces only partial records

### Pitfall 5: Cluster Conn Count Summary Line Trailing Text
**What goes wrong:** Summary line ends with `(Cluster-wide aggregated)` which breaks regex
**Why it happens:** Regex expects line to end after last `in use` value
**How to avoid:** Summary regex must account for trailing text or use `.*` at end
**Warning signs:** Summary record not captured, only 3 records instead of 4

### Pitfall 6: Index Ordering for packet-distribution
**What goes wrong:** `cisco_ftd_show_cluster_info_packet_distribution` (47 chars) is the longest template filename and must come first in the cisco_ftd block
**Why it happens:** New entry is longer than all existing entries
**How to avoid:** Insert at the top of the cisco_ftd index block
**Warning signs:** `test_index_order.py` failure

## Index Entries

### Complete Ordering (length-descending, alpha within same length)

All 12 cisco_ftd entries after Phase 5, in correct index order:

| Position | Filename (.textfsm) | Chars | Index Regex | New? |
|----------|---------------------|-------|-------------|------|
| 1 | cisco_ftd_show_cluster_info_packet_distribution | 47 | `sh[[ow]] cl[[uster]] i[[nfo]] p[[acket-distribution]]` | NEW |
| 2 | cisco_ftd_show_snort_tls_offload_tracker | 40 | `(?:cl[[uster]]\s+e[[xec]]\s+)?sh[[ow]] sn[[ort]] tl[[s-offload]] t[[racker]]` | NEW |
| 3 | cisco_ftd_show_crypto_accelerator_usage | 39 | (existing) | |
| 4 | cisco_ftd_show_vpn-sessiondb_anyconnect | 39 | (existing) | |
| 5 | cisco_ftd_show_cluster_resource_usage | 37 | `sh[[ow]] cl[[uster]] r[[esource]] u[[sage]]` | NEW |
| 6 | cisco_ftd_show_cluster_conn_count | 33 | `sh[[ow]] cl[[uster]] co[[nn]] co[[unt]]` | NEW |
| 7 | cisco_ftd_show_cluster_cpu_usage | 32 | (existing) | |
| 8 | cisco_ftd_show_cluster_memory | 29 | (existing) | |
| 9 | cisco_ftd_show_asp_drop | 23 | `(?:cl[[uster]]\s+e[[xec]]\s+)?sh[[ow]] as[[p]] d[[rop]]` | NEW |
| 10 | cisco_ftd_show_cpu_core | 23 | `(?:cl[[uster]]\s+e[[xec]]\s+)?sh[[ow]] cp[[u]] co[[re]]` | NEW |
| 11 | cisco_ftd_show_version | 22 | (existing) | |
| 12 | cisco_ftd_show_time | 19 | (existing) | |

**Note on same-length entries (23 chars):** `asp_drop` comes before `cpu_core` alphabetically.

### Index Regex Details

Commands with `cluster exec` prefix need the optional pattern `(?:cl[[uster]]\s+e[[xec]]\s+)?`:
- show asp drop -- YES (invoked as `cluster exec show asp drop`)
- show cpu core -- YES (invoked as `cluster exec show cpu core`)
- show snort tls-offload tracker -- YES (invoked as `cluster exec show snort tls-offload tracker`)
- show cluster resource usage -- NO (starts with `show cluster`, not `cluster exec show`)
- show cluster conn count -- NO (starts with `show cluster`)
- show cluster info packet-distribution -- NO (starts with `show cluster`)

## Code Examples

### Example 1: Phase 4 Standard Cluster Header (reference)
```
# From cisco_ftd_show_crypto_accelerator_usage.textfsm
Value Filldown NODE (\S+?)
Value Required IPSEC_SSL_CORES (\d+)

Start
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,}
  ^${IPSEC_SSL_CORES}\s+IPSec/SSL\s+crypto\s+cores -> ...
```

### Example 2: Phase 4 Summary+Per-Node Pattern (reference)
```
# From cisco_ftd_show_cluster_cpu_usage.textfsm
Value Filldown NODE (\S+?)
Value Required CPU_5SEC (\d+)

Start
  ^Usage\s+Summary\s+In\s+${NODE}:\*+
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,}
  ^CPU\s+[Uu]tilization\s+for\s+5\s+seconds\s+=\s+${CPU_5SEC}% -> ...
```

### Example 3: v1.0 ASA asp_drop with Continue on Section Header (reference)
```
# From cisco_asa_show_asp_drop.textfsm
Value Filldown SECTION (.+?)
Value Required REASON_DESCRIPTION (.+?)
Value Required REASON_CODE (\S+)
Value COUNT (\d+)

Start
  ^\s*(\S.+)\s+drop:\s*$$ -> Continue
  ^\s*${SECTION}\s+drop:\s*$$
  ^\s+${REASON_DESCRIPTION}\s+\(${REASON_CODE}\)\s+${COUNT}\s*$$ -> Record
```

### Example 4: YAML Fixture Format (all values quoted as strings)
```yaml
---
- asp_drop:  # Example for show asp drop, per record
  - node: "fp3140-1"
    section: "Frame"
    name: "Dst MAC L2 Lookup Failed"
    short_name: "dst-l2_lookup-fail"
    count: "96"
```

## Expected Record Counts

| Command | Records | Breakdown |
|---------|---------|-----------|
| show cpu core | 84 | 28 cores x 3 nodes |
| show asp drop | 7 | 3 (node1) + 2 (node2) + 2 (node3); empty Flow drop produces 0 |
| show cluster resource usage | 34 | 16 (summary) + 6 + 6 + 6 (per-node) |
| show cluster info packet-distribution | 3 | 1 per unit |
| show snort tls-offload tracker | 3 | 1 per node (14 fields each) |
| show cluster conn count | 4 | 1 summary + 3 per-node |

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest (existing) |
| Config file | existing pytest configuration |
| Quick run command | `cd /Users/phagen/conductor/workspaces/ntc-templates/casablanca && .venv/bin/python -m pytest tests/cisco_ftd/ -x -q` |
| Full suite command | `cd /Users/phagen/conductor/workspaces/ntc-templates/casablanca && .venv/bin/python -m pytest tests/ -x -q` |

### Phase Requirements -> Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| FTD-06 | show cpu core parses 84 records | unit | `.venv/bin/python -m pytest tests/cisco_ftd/show_cpu_core/ -x` | Wave 0 |
| FTD-07 | show asp drop parses 7 records with sections | unit | `.venv/bin/python -m pytest tests/cisco_ftd/show_asp_drop/ -x` | Wave 0 |
| FTD-08 | show cluster resource usage parses 34 records | unit | `.venv/bin/python -m pytest tests/cisco_ftd/show_cluster_resource_usage/ -x` | Wave 0 |
| FTD-09 | show cluster info packet-distribution parses 3 records | unit | `.venv/bin/python -m pytest tests/cisco_ftd/show_cluster_info_packet_distribution/ -x` | Wave 0 |
| FTD-10 | show snort tls-offload tracker parses 3 records | unit | `.venv/bin/python -m pytest tests/cisco_ftd/show_snort_tls_offload_tracker/ -x` | Wave 0 |
| FTD-11 | show cluster conn count parses 4 records | unit | `.venv/bin/python -m pytest tests/cisco_ftd/show_cluster_conn_count/ -x` | Wave 0 |

### Sampling Rate
- **Per task commit:** `.venv/bin/python -m pytest tests/cisco_ftd/ -x -q`
- **Per wave merge:** `.venv/bin/python -m pytest tests/ -x -q`
- **Phase gate:** Full suite green before `/gsd:verify-work`

### Wave 0 Gaps
- [ ] `tests/cisco_ftd/show_cpu_core/cisco_ftd_show_cpu_core.raw` -- raw output fixture
- [ ] `tests/cisco_ftd/show_cpu_core/cisco_ftd_show_cpu_core.yml` -- expected parsed data
- [ ] `tests/cisco_ftd/show_asp_drop/cisco_ftd_show_asp_drop.raw`
- [ ] `tests/cisco_ftd/show_asp_drop/cisco_ftd_show_asp_drop.yml`
- [ ] `tests/cisco_ftd/show_cluster_resource_usage/cisco_ftd_show_cluster_resource_usage.raw`
- [ ] `tests/cisco_ftd/show_cluster_resource_usage/cisco_ftd_show_cluster_resource_usage.yml`
- [ ] `tests/cisco_ftd/show_cluster_info_packet_distribution/cisco_ftd_show_cluster_info_packet_distribution.raw`
- [ ] `tests/cisco_ftd/show_cluster_info_packet_distribution/cisco_ftd_show_cluster_info_packet_distribution.yml`
- [ ] `tests/cisco_ftd/show_snort_tls_offload_tracker/cisco_ftd_show_snort_tls_offload_tracker.raw`
- [ ] `tests/cisco_ftd/show_snort_tls_offload_tracker/cisco_ftd_show_snort_tls_offload_tracker.yml`
- [ ] `tests/cisco_ftd/show_cluster_conn_count/cisco_ftd_show_cluster_conn_count.raw`
- [ ] `tests/cisco_ftd/show_cluster_conn_count/cisco_ftd_show_cluster_conn_count.yml`

## Open Questions

1. **show asp drop: "Last clearing" line format consistency**
   - What we know: Each section ends with `Last clearing: HH:MM:SS UTC Mon DD YYYY by user`
   - What's unclear: Whether this line always appears, or only when clearing has occurred
   - Recommendation: Match with `^\s*Last\s+clearing:` and skip (do not capture)

2. **show cluster conn count: summary trailing text**
   - What we know: Summary ends with `(Cluster-wide aggregated)`
   - What's unclear: Whether this text is always present or version-dependent
   - Recommendation: Use `.*` or explicit match after last `in use` value to handle both cases

## Sources

### Primary (HIGH confidence)
- `/Users/phagen/src/get-asa-stats/ftd_device_responses.yaml` -- actual FTD command output for all 6 commands
- Phase 4 templates (cisco_ftd_show_cluster_cpu_usage.textfsm, cisco_ftd_show_crypto_accelerator_usage.textfsm) -- established patterns
- v1.0 ASA templates (cisco_asa_show_asp_drop.textfsm, cisco_asa_show_cpu_core.textfsm, cisco_asa_show_resource_usage.textfsm) -- adaptation patterns
- Phase 4 summaries (04-01-SUMMARY.md, 04-02-SUMMARY.md) -- decisions and lessons learned

### Secondary (MEDIUM confidence)
- `.planning/research/PITFALLS.md` -- pre-identified pitfalls for FTD templates

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- no new dependencies, using established infrastructure
- Architecture: HIGH -- all 6 templates have clear patterns from Phase 4 or v1.0
- Pitfalls: HIGH -- identified from actual output data and v1.0 experience

**Research date:** 2026-03-18
**Valid until:** 2026-04-18 (stable -- TextFSM patterns don't change)
