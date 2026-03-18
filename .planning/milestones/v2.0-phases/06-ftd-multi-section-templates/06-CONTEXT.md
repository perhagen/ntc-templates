# Phase 6: FTD Multi-Section Templates - Context

**Gathered:** 2026-03-18
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase delivers four cisco_ftd TextFSM templates for FTD commands with multiple distinct sections per node or pipe-filtered output: show snort statistics, show asp inspect-dp snort, show interface (port-channel), and show traffic drop (synthetic name for pipe-filtered command). All build on cluster parsing patterns from Phases 4-5.

</domain>

<decisions>
## Implementation Decisions

### Cluster Parsing Patterns (from Phase 4-5)
- Standard cluster header: `^\s*(\S+?)(?:\(LOCAL\))?:\*{5,}` with `Value Filldown NODE`
- No `-> Continue` on cluster header rules
- Non-greedy `\S+?` for NODE to strip (LOCAL) suffix
- "cluster exec" dropped from template names
- Hyphenated CLI commands use hyphens in filenames (per Phase 5 finding)

### show snort statistics — Multi-Section Per-Node
- 3 counter sections per node: Packet Counters, Flow Counters, Misc Counters
- Each section has key-value pairs
- Need Filldown NODE + Filldown SECTION
- Multiple fields across sections

### show asp inspect-dp snort — Table with Summary Row
- Per-node instance table with ID, PID, CPU_TOTAL, CPU_USR, CPU_SYS, CONNS, SEGS_PKTS, STATUS
- Summary row at end of each node block lacks PID and STATUS
- Skip summary rows OR handle as special case (Claude's discretion)
- Use `Value Required` on a field present in data rows but not summary

### show interface (port-channel) — Multi-Field Single Record Per Node
- Adapts v1.0 ASA show_interface pattern with NODE added
- Port-channel 10 and 20 share one template (interface name parsed from output)
- 20+ fields including traffic stats and hardware counters
- Per-node blocks with standard cluster headers

### show traffic drop — Pipe-Filtered Synthetic Name
- Synthetic name for `show traffic | include drop`
- Similar to v1.0 ASA show_traffic_drop but may have per-node output
- Simple capture of drop rate lines

### Claude's Discretion
- Exact Value field names and regex patterns
- Number and grouping of plans within this phase
- Whether show snort statistics uses single-record or multi-record per node
- How to handle show asp inspect-dp snort summary rows

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- Phase 4-5 FTD templates provide all cluster header patterns
- v1.0 ASA show_interface (42 Values, 104 lines) provides direct adaptation pattern
- v1.0 ASA show_traffic_drop provides synthetic naming pattern

### Established Patterns
- Three-artifact contract: .textfsm + index entry + .raw/.yml fixture pair
- Filldown NODE + Required primary field
- Index ordering: longest filename first (CI-enforced)
- Source data: `/Users/phagen/src/get-asa-stats/ftd_device_responses.yaml`

### Integration Points
- `ntc_templates/templates/index` — add entries
- `tests/cisco_ftd/{command}/` — fixture directories

</code_context>

<specifics>
## Specific Ideas

No specific requirements — infrastructure phase following established patterns.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope

</deferred>
