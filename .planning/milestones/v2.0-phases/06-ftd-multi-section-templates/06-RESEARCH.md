# Phase 6: FTD Multi-Section Templates - Research

**Researched:** 2026-03-18
**Domain:** TextFSM template authoring for Cisco FTD cluster commands with multi-section output
**Confidence:** HIGH

## Summary

Phase 6 delivers four cisco_ftd TextFSM templates for commands with multiple distinct sections per node or pipe-filtered output. All four commands have been analyzed from `ftd_device_responses.yaml` with exact output structures mapped. Three templates (show_snort_statistics, show_asp_inspect-dp_snort, show_interface) use the standard cluster header pattern established in Phase 4-5. The fourth (show_traffic_drop) is a pipe-filtered synthetic command with no cluster headers.

The templates build directly on patterns established in Phases 4-5: Filldown NODE with non-greedy `\S+?`, no `-> Continue` on header rules, `Value Required` to prevent empty records, and hyphenated CLI commands preserved in filenames. The v1.0 ASA show_interface template (42 Values, 104 lines) provides the most direct adaptation pattern, though the FTD output is simpler (port-channel only, fewer fields). The FTD show_traffic_drop is notably different from the ASA version — it has no `Packet drop rate` or `Total packets dropped` lines, only individual interface drop rate lines without interface context.

**Primary recommendation:** Implement as 2 plans: Plan 1 handles show_snort_statistics and show_asp_inspect-dp_snort (multi-row-per-node patterns), Plan 2 handles show_interface and show_traffic_drop (adaptation patterns with full suite validation).

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- Standard cluster header: `^\s*(\S+?)(?:\(LOCAL\))?:\*{5,}` with `Value Filldown NODE`
- No `-> Continue` on cluster header rules
- Non-greedy `\S+?` for NODE to strip (LOCAL) suffix
- "cluster exec" dropped from template names
- Hyphenated CLI commands use hyphens in filenames (per Phase 5 finding)
- show snort statistics: 3 counter sections per node (Packet Counters, Flow Counters, Miscellaneous Counters), needs Filldown NODE + Filldown SECTION, multiple fields across sections
- show asp inspect-dp snort: Per-node instance table with ID, PID, CPU_TOTAL, CPU_USR, CPU_SYS, CONNS, SEGS_PKTS, STATUS; summary row at end lacks PID and STATUS; use `Value Required` on a field present in data rows but not summary
- show interface (port-channel): Adapts v1.0 ASA show_interface pattern with NODE added; port-channel 10 and 20 share one template; 20+ fields including traffic stats; per-node blocks with standard cluster headers
- show traffic drop: Synthetic name for `show traffic | include drop`; similar to v1.0 ASA show_traffic_drop but may have per-node output

### Claude's Discretion
- Exact Value field names and regex patterns
- Number and grouping of plans within this phase
- Whether show snort statistics uses single-record or multi-record per node
- How to handle show asp inspect-dp snort summary rows

### Deferred Ideas (OUT OF SCOPE)
None
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| FTD-12 | TextFSM template for `show snort statistics` with NODE + packet/flow/misc counter fields (3 sections per node) | Output analyzed: 3 sections x 3 nodes, 17 counter fields total. Single-record-per-node recommended (all fields collapse into one record). Filldown NODE pattern from Phase 4-5. |
| FTD-13 | TextFSM template for `show asp inspect-dp snort` with NODE, ID, PID, CPU fields, CONNS, SEGS_PKTS, STATUS | Output analyzed: 32 instance rows + 1 summary row per node (3 nodes = 96 data rows). Use `Value Required STATUS` to skip summary rows. CPU parsing needs parenthetical extraction. |
| FTD-14 | TextFSM template for `show interface` with NODE + 20+ fields (port-channel 10 and 20 share this template) | Output analyzed: single record per node per interface. 17 fields identified from FTD output (simpler than ASA's 42). Adapts v1.0 ASA pattern with NODE added. |
| FTD-15 | TextFSM template for `show traffic drop` (synthetic name for `show traffic \| include drop`) | Output analyzed: 24 lines of alternating 1min/5min drop rates, no interface context, no cluster headers. Each line pair becomes one record with DROP_RATE_1MIN and DROP_RATE_5MIN. |
</phase_requirements>

## Standard Stack

No new libraries needed. All tools from Phases 4-5 apply unchanged.

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| textfsm | existing | Template engine | Project foundation |
| pytest | existing | Test runner | 4807 tests passing |

### Patterns from Prior Phases
| Pattern | Source | Reuse |
|---------|--------|-------|
| Filldown NODE + cluster header | Phase 4 | show_snort_statistics, show_asp_inspect-dp_snort, show_interface |
| Filldown SECTION with Continue | Phase 5 (show_asp_drop) | show_snort_statistics |
| Key-value per-node flattening | Phase 5 (show_snort_tls-offload_tracker) | show_snort_statistics |
| Value Required for row filtering | Phase 5 | show_asp_inspect-dp_snort |
| v1.0 ASA show_interface | Phase 2 | show_interface (direct adaptation) |
| Synthetic command naming | Phase 3 (show_traffic_drop) | show_traffic_drop |

## Architecture Patterns

### Template Design: show_snort_statistics (FTD-12)

**Structure:** 3 sections per node, key-value pairs within each section, 3 nodes.

**Actual output structure per node:**
```
fp3140-N:****...
Packet Counters:
  Passed Packets                                              647901931
  Blocked Packets                                              10899588
  Injected Packets                                             10899588
  Packets bypassed (Snort Down)                                       0
  Packets bypassed (Snort Busy)                                       0
Flow Counters:
  Fast-Forwarded Flows                                                0
  Blacklisted Flows                                                   0
Miscellaneous Counters:
  Start-of-Flow events                                                0
  End-of-Flow events                                            1214889
  ... (10 more fields)
```

**Recommendation: Single record per node (not multi-record with SECTION).**
- All 17 counter field names are unique across sections (no name collisions)
- A single record per node with 17+ fields is more useful than 17 records with SECTION/NAME/VALUE
- This matches the show_snort_tls-offload_tracker pattern from Phase 5 (flatten key-values into one record)
- Use `Value Required` on last field to emit record at end of node block
- No Filldown SECTION needed — just match each line directly to its named field

**17 Value fields:**
```
Value Filldown NODE (\S+?)
Value PASSED_PACKETS (\d+)
Value BLOCKED_PACKETS (\d+)
Value INJECTED_PACKETS (\d+)
Value BYPASSED_SNORT_DOWN (\d+)
Value BYPASSED_SNORT_BUSY (\d+)
Value FAST_FORWARDED_FLOWS (\d+)
Value BLACKLISTED_FLOWS (\d+)
Value START_OF_FLOW_EVENTS (\d+)
Value END_OF_FLOW_EVENTS (\d+)
Value DENIED_FLOW_EVENTS (\d+)
Value FRAMES_FWD_TO_SNORT_BEFORE_DROP (\d+)
Value INJECT_PACKETS_DROPPED (\d+)
Value TCP_ACK_BYPASS_PACKETS (\d+)
Value TCP_META_ACK_PACKETS (\d+)
Value PORTSCAN_EVENTS (\d+)
Value PACKET_DECODE_OPTIMIZED (\d+)
Value Required PACKET_DECODE_LEGACY (\d+)
```

**Record emission:** Use `Value Required PACKET_DECODE_LEGACY` (last field in each node block). When the next cluster header or EOF arrives, only records with this field populated emit.

**Expected output:** 3 records (one per node), each with NODE + 17 counter fields.

### Template Design: show_asp_inspect-dp_snort (FTD-13)

**Structure:** Per-node table with header, 32 data rows, separator lines, and a Summary row.

**Actual data row format:**
```
0  62413  58% ( 57%|  0%)   6          1        READY
```

**Summary row format (to be SKIPPED):**
```
Summary   61% ( 61%|  0%)  83         22
```

**Key parsing challenge:** CPU_TOTAL, CPU_USR, CPU_SYS are embedded in `58% ( 57%|  0%)` format.

**Value fields:**
```
Value Filldown NODE (\S+?)
Value Required ID (\d+)
Value PID (\d+)
Value CPU_TOTAL (\d+)
Value CPU_USR (\d+)
Value CPU_SYS (\d+)
Value CONNS (\d+)
Value SEGS_PKTS (\d+)
Value STATUS (\S+)
```

**Use `Value Required ID` to skip Summary rows** — Summary has no numeric ID field. The data row regex extracts ID, PID, and the three CPU values from the parenthetical format.

**Data row regex:**
```
^\s*${ID}\s+${PID}\s+${CPU_TOTAL}%\s+\(\s*${CPU_USR}%\|\s*${CPU_SYS}%\)\s+${CONNS}\s+${SEGS_PKTS}\s+${STATUS}\s*$$ -> Record
```

**Lines to skip:**
- `SNORT Inspect Instance Status Info` — title
- `Id Pid       Cpu-Usage    Conns      Segs/Pkts  Status` — column header
- `          tot (usr | sys)` — sub-header
- `-- ----- ----...` — separator lines
- `Summary   61% ...` — summary row (no ID, no STATUS)

**Expected output:** 96 records (32 instances x 3 nodes), each with NODE + 8 fields.

### Template Design: show_interface (FTD-14)

**Structure:** Per-node blocks with standard cluster header, one interface record per node.

**Actual output per node:**
```
Interface Port-channel10 "Outside", is up, line protocol is up
  Hardware is EtherSVI, BW 20000 Mbps, DLY 1000 usec
	MAC address 6c29.d2e6.5a35, MTU 1500
	IP address 192.168.0.1, subnet mask 255.255.255.0
  Traffic Statistics for "Outside":
	1458812 packets input, 113969240 bytes
	8604148 packets output, 9880998313 bytes
	75319 packets dropped
      1 minute input rate 0 pkts/sec,  12 bytes/sec
      ... (rate lines)
```

**Simplified from ASA's 42 Values.** FTD port-channel output has fewer fields (no hardware error counters, no duplex/speed, no tunnel info). Focus on the fields actually present.

**Value fields (17 fields + NODE):**
```
Value Filldown NODE (\S+?)
Value Required INTERFACE (\S+)
Value INTERFACE_ZONE (.+?)
Value LINK_STATUS (.+?)
Value PROTOCOL_STATUS (.*)
Value HARDWARE_TYPE (\S+)
Value BANDWIDTH (\d+\s+\S+)
Value DELAY (\d+\s+\S+)
Value MAC_ADDRESS ([a-zA-Z0-9]+\.[a-zA-Z0-9]+\.[a-zA-Z0-9]+)
Value MTU (\d+)
Value IP_ADDRESS (\d+\.\d+\.\d+\.\d+)
Value NETMASK (\d+\.\d+\.\d+\.\d+)
Value INPUT_PACKETS (\d+)
Value INPUT_BYTES (\d+)
Value OUTPUT_PACKETS (\d+)
Value OUTPUT_BYTES (\d+)
Value DROPPED_PACKETS (\d+)
Value ONEMIN_IN_PPS (\d+)
Value ONEMIN_IN_RATE (\d+)
Value ONEMIN_OUT_PPS (\d+)
Value ONEMIN_OUT_RATE (\d+)
Value ONEMIN_DROP_RATE (\d+)
Value FIVEMIN_IN_PPS (\d+)
Value FIVEMIN_IN_RATE (\d+)
Value FIVEMIN_OUT_PPS (\d+)
Value FIVEMIN_OUT_RATE (\d+)
Value FIVEMIN_DROP_RATE (\d+)
```

**Record emission:** Use `-> Record` on the last rate line (5 minute drop rate), or rely on the next cluster header / EOF. Given multi-node output, emit on the 5-minute drop rate line is safest.

**Note:** Both port-channel 10 ("Outside") and port-channel 20 ("Inside") produce identical output structure, differing only in values. A single template handles both.

**Expected output:** 3 records per port-channel command (one per node). Test with port-channel 10 data. Port-channel 20 uses the same template via index regex.

### Template Design: show_traffic_drop (FTD-15)

**Structure:** No cluster headers. Pipe-filtered output is just alternating 1min/5min drop rate lines.

**Actual output (24 lines total):**
```
      1 minute drop rate, 1 pkts/sec
      5 minute drop rate, 0 pkts/sec
      1 minute drop rate, 0 pkts/sec
      5 minute drop rate, 0 pkts/sec
      ... (repeats)
```

**Key difference from ASA show_traffic_drop:** ASA version had `Packet drop rate: N pkts/sec` and `Total packets dropped: N` lines. FTD version has only the raw rate lines from `show traffic | include drop` — alternating 1min and 5min drop rate lines, 2 per interface, with no interface context.

**Design choice:** Each pair (1min line + 5min line) becomes one record. Use the 1min line to capture DROP_RATE_1MIN and the 5min line to capture DROP_RATE_5MIN + emit Record.

**Value fields:**
```
Value DROP_RATE_1MIN (\d+)
Value Required DROP_RATE_5MIN (\d+)
```

**Rules:**
```
Start
  ^\s+1\s+minute\s+drop\s+rate,\s+${DROP_RATE_1MIN}\s+pkts/sec
  ^\s+5\s+minute\s+drop\s+rate,\s+${DROP_RATE_5MIN}\s+pkts/sec -> Record
  ^\s*$$
  ^. -> Error
```

**Expected output:** 12 records (24 lines / 2 per record). Each has DROP_RATE_1MIN and DROP_RATE_5MIN.

## Index Ordering

**Current index has 12 cisco_ftd entries. Adding 4 new entries.**

New entries sorted by template filename length (longest first), inserted among existing entries:

| Filename | Length | Position |
|----------|--------|----------|
| cisco_ftd_show_cluster_info_packet-distribution | 47 | existing (1st) |
| cisco_ftd_show_snort_tls-offload_tracker | 40 | existing |
| cisco_ftd_show_crypto_accelerator_usage | 39 | existing |
| cisco_ftd_show_vpn-sessiondb_anyconnect | 39 | existing |
| cisco_ftd_show_cluster_resource_usage | 37 | existing |
| **cisco_ftd_show_asp_inspect-dp_snort** | **35** | **NEW — after cluster_resource_usage (37)** |
| cisco_ftd_show_cluster_conn_count | 33 | existing |
| cisco_ftd_show_cluster_cpu_usage | 32 | existing |
| **cisco_ftd_show_snort_statistics** | **31** | **NEW — after cluster_cpu_usage (32)** |
| cisco_ftd_show_cluster_memory | 29 | existing |
| **cisco_ftd_show_traffic_drop** | **27** | **NEW — after cluster_memory (29)** |
| **cisco_ftd_show_interface** | **24** | **NEW — after traffic_drop (27)** |
| cisco_ftd_show_asp_drop | 23 | existing |
| cisco_ftd_show_cpu_core | 23 | existing |
| cisco_ftd_show_version | 22 | existing |
| cisco_ftd_show_time | 19 | existing |

**Index regex patterns for new entries:**
```
cisco_ftd_show_asp_inspect-dp_snort.textfsm, .*, cisco_ftd, (?:cl[[uster]]\s+e[[xec]]\s+)?sh[[ow]] as[[p]] i[[nspect-dp]] s[[nort]]
cisco_ftd_show_snort_statistics.textfsm, .*, cisco_ftd, (?:cl[[uster]]\s+e[[xec]]\s+)?sh[[ow]] sn[[ort]] st[[atistics]]
cisco_ftd_show_traffic_drop.textfsm, .*, cisco_ftd, sh[[ow]] tra[[ffic]] dr[[op]]
cisco_ftd_show_interface.textfsm, .*, cisco_ftd, (?:cl[[uster]]\s+e[[xec]]\s+)?sh[[ow]] int[[erface]]
```

**Note:** show_traffic_drop has no `cluster exec` prefix (pipe-filtered command). show_interface needs the optional cluster exec prefix since `cluster exec show interface port-channel N` is the actual command.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| CPU percentage parsing with parentheticals | Custom string manipulation | Single regex `(\d+)%\s+\(\s*(\d+)%\|\s*(\d+)%\)` | TextFSM regex handles the `58% ( 57%|  0%)` format directly |
| Summary row filtering | State-machine logic | `Value Required ID` | TextFSM discards records missing Required fields |
| Multi-interface template | Separate templates per port-channel | Single template with INTERFACE field | Interface name parsed from output, not command |

## Common Pitfalls

### Pitfall 1: show_asp_inspect-dp_snort CPU format parsing
**What goes wrong:** The `58% ( 57%|  0%)` CPU format has whitespace inside parentheses and a pipe separator that can break naive regex.
**Why it happens:** Fields are not cleanly delimited; the percent signs and parentheses are part of the data.
**How to avoid:** Use the exact regex: `(\d+)%\s+\(\s*(\d+)%\|\s*(\d+)%\)` which handles variable whitespace.
**Warning signs:** CPU values come back empty or wrong.

### Pitfall 2: show_asp_inspect-dp_snort separator and header lines
**What goes wrong:** The `-- ----- ----...` separator lines and column headers hit the `^. -> Error` catch-all.
**Why it happens:** These lines exist between the cluster header and data rows, and after the data before Summary.
**How to avoid:** Add explicit skip rules for separator lines (`^--\s+--`), the title line (`^\s*SNORT\s+Inspect`), column headers (`^\s*Id\s+Pid`), subheaders (`^\s+tot\s+\(usr`), and the Summary line (`^\s*Summary`).
**Warning signs:** Error state triggered on test execution.

### Pitfall 3: show_snort_statistics section headers
**What goes wrong:** Section header lines like `Packet Counters:` could hit Error if not matched.
**Why it happens:** With single-record-per-node design, section headers are just noise to skip.
**How to avoid:** Add skip rules for section headers: `^\s*(Packet|Flow|Miscellaneous)\s+Counters:\s*$$`
**Warning signs:** Error on section header lines.

### Pitfall 4: Tab characters in show_interface output
**What goes wrong:** The FTD show_interface output uses TAB characters (not spaces) for some indentation (visible in the MAC/MTU and IP address lines).
**Why it happens:** Cisco CLI output uses mixed tab/space indentation.
**How to avoid:** Use `\s+` (which matches both tabs and spaces) rather than literal space sequences in regex patterns.
**Warning signs:** Fields not captured on lines with tab indentation.

### Pitfall 5: show_traffic_drop has no interface context
**What goes wrong:** The pipe-filtered output loses all interface names — just raw drop rate lines.
**Why it happens:** `show traffic | include drop` strips everything except matching lines.
**How to avoid:** Accept that records are positional (no interface identifier). Document this in fixture comments.
**Warning signs:** N/A — this is a data limitation, not a template issue.

### Pitfall 6: show_interface Record emission timing
**What goes wrong:** If using `-> Record` on a specific line, but the line doesn't appear in some output variants, records may not emit.
**Why it happens:** Different interface types may have slightly different output.
**How to avoid:** Use `-> Record` on the last consistently-present line (5 minute drop rate). Also ensure the next cluster header triggers a Record for the previous block.
**Warning signs:** Missing records for some nodes.

## Code Examples

### show_snort_statistics template (verified pattern from tls-offload_tracker)
```textfsm
Value Filldown NODE (\S+?)
Value PASSED_PACKETS (\d+)
Value BLOCKED_PACKETS (\d+)
Value INJECTED_PACKETS (\d+)
Value BYPASSED_SNORT_DOWN (\d+)
Value BYPASSED_SNORT_BUSY (\d+)
Value FAST_FORWARDED_FLOWS (\d+)
Value BLACKLISTED_FLOWS (\d+)
Value START_OF_FLOW_EVENTS (\d+)
Value END_OF_FLOW_EVENTS (\d+)
Value DENIED_FLOW_EVENTS (\d+)
Value FRAMES_FWD_TO_SNORT_BEFORE_DROP (\d+)
Value INJECT_PACKETS_DROPPED (\d+)
Value TCP_ACK_BYPASS_PACKETS (\d+)
Value TCP_META_ACK_PACKETS (\d+)
Value PORTSCAN_EVENTS (\d+)
Value PACKET_DECODE_OPTIMIZED (\d+)
Value Required PACKET_DECODE_LEGACY (\d+)

Start
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,}
  ^\s*(Packet|Flow|Miscellaneous)\s+Counters:\s*$$
  ^\s+Passed\s+Packets\s+${PASSED_PACKETS}\s*$$
  ^\s+Blocked\s+Packets\s+${BLOCKED_PACKETS}\s*$$
  ^\s+Injected\s+Packets\s+${INJECTED_PACKETS}\s*$$
  ^\s+Packets\s+bypassed\s+\(Snort\s+Down\)\s+${BYPASSED_SNORT_DOWN}\s*$$
  ^\s+Packets\s+bypassed\s+\(Snort\s+Busy\)\s+${BYPASSED_SNORT_BUSY}\s*$$
  ^\s+Fast-Forwarded\s+Flows\s+${FAST_FORWARDED_FLOWS}\s*$$
  ^\s+Blacklisted\s+Flows\s+${BLACKLISTED_FLOWS}\s*$$
  ^\s+Start-of-Flow\s+events\s+${START_OF_FLOW_EVENTS}\s*$$
  ^\s+End-of-Flow\s+events\s+${END_OF_FLOW_EVENTS}\s*$$
  ^\s+Denied\s+flow\s+events\s+${DENIED_FLOW_EVENTS}\s*$$
  ^\s+Frames\s+forwarded\s+to\s+Snort\s+before\s+drop\s+${FRAMES_FWD_TO_SNORT_BEFORE_DROP}\s*$$
  ^\s+Inject\s+packets\s+dropped\s+${INJECT_PACKETS_DROPPED}\s*$$
  ^\s+TCP\s+Ack\s+bypass\s+Packets\s+${TCP_ACK_BYPASS_PACKETS}\s*$$
  ^\s+TCP\s+Meta-Ack\s+Packets\s+${TCP_META_ACK_PACKETS}\s*$$
  ^\s+Portscan\s+Events\s+${PORTSCAN_EVENTS}\s*$$
  ^\s+Packet\s+decode\s+optimized\s+${PACKET_DECODE_OPTIMIZED}\s*$$
  ^\s+Packet\s+decode\s+legacy\s+${PACKET_DECODE_LEGACY}\s*$$ -> Record
  ^\s*$$
  ^. -> Error
```

### show_asp_inspect-dp_snort data row regex
```textfsm
  ^\s*${ID}\s+${PID}\s+${CPU_TOTAL}%\s+\(\s*${CPU_USR}%\|\s*${CPU_SYS}%\)\s+${CONNS}\s+${SEGS_PKTS}\s+${STATUS}\s*$$ -> Record
```

### show_traffic_drop template (complete)
```textfsm
Value DROP_RATE_1MIN (\d+)
Value Required DROP_RATE_5MIN (\d+)

Start
  ^\s+1\s+minute\s+drop\s+rate,\s+${DROP_RATE_1MIN}\s+pkts/sec
  ^\s+5\s+minute\s+drop\s+rate,\s+${DROP_RATE_5MIN}\s+pkts/sec -> Record
  ^\s*$$
  ^. -> Error
```

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest (existing) |
| Config file | existing setup.cfg / pytest configuration |
| Quick run command | `pytest tests/cisco_ftd/ -x -q` |
| Full suite command | `pytest tests/ -q` |

### Phase Requirements to Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| FTD-12 | show_snort_statistics parses 3 records (1 per node) with 17 counter fields | unit | `pytest tests/cisco_ftd/show_snort_statistics/ -x` | Wave 0 |
| FTD-13 | show_asp_inspect-dp_snort parses 96 records (32 x 3 nodes), skips Summary | unit | `pytest tests/cisco_ftd/show_asp_inspect-dp_snort/ -x` | Wave 0 |
| FTD-14 | show_interface parses 3 records with 27 fields per node | unit | `pytest tests/cisco_ftd/show_interface/ -x` | Wave 0 |
| FTD-15 | show_traffic_drop parses 12 records of drop rate pairs | unit | `pytest tests/cisco_ftd/show_traffic_drop/ -x` | Wave 0 |

### Sampling Rate
- **Per task commit:** `pytest tests/cisco_ftd/ -x -q`
- **Per wave merge:** `pytest tests/ -q`
- **Phase gate:** Full suite green before `/gsd:verify-work`

### Wave 0 Gaps
- [ ] `tests/cisco_ftd/show_snort_statistics/cisco_ftd_show_snort_statistics.raw` + `.yml`
- [ ] `tests/cisco_ftd/show_asp_inspect-dp_snort/cisco_ftd_show_asp_inspect-dp_snort.raw` + `.yml`
- [ ] `tests/cisco_ftd/show_interface/cisco_ftd_show_interface.raw` + `.yml`
- [ ] `tests/cisco_ftd/show_traffic_drop/cisco_ftd_show_traffic_drop.raw` + `.yml`
- [ ] 4 index entries (must accompany their fixtures)

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Multi-record SECTION/NAME/VALUE for counters | Single-record with named fields per node | Phase 5 (tls-offload_tracker) | More useful output, fewer records |
| Continue on cluster headers | No Continue (causes Error catch-all) | Phase 4 | Mandatory for correctness |
| Greedy NODE regex | Non-greedy `\S+?` | Phase 4 | Strips (LOCAL) suffix |
| Underscores for hyphenated commands | Preserve hyphens in filenames | Phase 5 | Test framework compatibility |

## Open Questions

1. **show_interface: Record emission strategy**
   - What we know: Each node block ends with `5 minute drop rate` line, followed by blank lines
   - What's unclear: Whether to use `-> Record` on the 5-minute drop rate line or rely on next header/EOF
   - Recommendation: Use `-> Record` on the 5-minute drop rate line for explicit emission, plus have the cluster header rule do `-> Continue.Record` to handle any edge cases. Actually, since Continue is problematic, just use Record on the 5-minute drop rate line.

2. **show_interface: BANDWIDTH and DELAY field formats**
   - What we know: FTD output shows `BW 20000 Mbps, DLY 1000 usec`
   - What's unclear: Whether to capture just the number or include the unit
   - Recommendation: Capture just the number (`\d+`) per project convention of "capture numbers only; units are implicit"

## Sources

### Primary (HIGH confidence)
- `ftd_device_responses.yaml` — exact command output analyzed for all 4 commands
- Phase 4-5 SUMMARY.md files — established patterns and decisions
- Existing FTD templates (show_snort_tls-offload_tracker, show_asp_drop, show_crypto_accelerator_usage) — verified working patterns
- v1.0 ASA show_interface.textfsm (104 lines, 42 Values) — adaptation source
- v1.0 ASA show_traffic_drop.textfsm — synthetic command pattern source

### Secondary (MEDIUM confidence)
- PITFALLS.md research — known failure modes for these command types

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — no new tools, all patterns from prior phases
- Architecture: HIGH — all output structures analyzed from actual data
- Pitfalls: HIGH — informed by Phase 4-5 experience and v1.0 lessons

**Research date:** 2026-03-18
**Valid until:** 2026-04-18 (stable — TextFSM and command outputs don't change)
