# Phase 5: FTD Tabular Cluster Templates - Context

**Gathered:** 2026-03-18
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase delivers six cisco_ftd TextFSM templates for FTD commands that produce tabular multi-row output per cluster node: show cpu core, show asp drop, show cluster resource usage, show cluster info packet-distribution, show snort tls-offload tracker, and show cluster conn count. All use the cluster-aware parsing patterns established in Phase 4.

</domain>

<decisions>
## Implementation Decisions

### Cluster Parsing Patterns (from Phase 4)
- Standard cluster header: `^\s*(\S+?)(?:\(LOCAL\))?:\*{5,}` with `Value Filldown NODE`
- Summary blocks: capture as NODE="Cluster" using `^Usage\s+Summary\s+In\s+${NODE}:\*+`
- No `-> Continue` on header rules (causes Error catch-all to fire)
- Non-greedy `\S+?` for NODE to strip (LOCAL) suffix
- "cluster exec" dropped from template names (handled via index regex)

### show cpu core — Multi-Row Per-Node
- Reuses ASA show_cpu_core pattern but adds Filldown NODE
- 28 cores per node × 3 nodes = 84 records expected
- Fields: NODE, CORE, CPU_5SEC, CPU_1MIN, CPU_5MIN

### show asp drop — Row-Based with Filldown SECTION
- Follows v1.0 ASA show_asp_drop row-based design (not 117-column upstream)
- Adds Filldown NODE for cluster-aware parsing
- Fields: NODE, SECTION, NAME, SHORT_NAME, COUNT
- Empty sections (header but no data) must not produce records — use `Value Required NAME`

### show cluster resource usage — Tabular
- Summary + per-node pattern (like Phase 4 cpu/memory)
- Fields: NODE, RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT
- Must handle N/A and "unlimited" as valid values for PEAK/LIMIT

### show cluster info packet-distribution — Simple Table
- No cluster exec prefix — this is a cluster-native command
- Fields: UNIT, TOTAL_RCVD, FWD, LOCALLY_PROCESSED (plus any additional columns)

### show snort tls-offload tracker — Key-Value Per-Node
- Standard cluster headers followed by key-value pairs per node
- ~14 counter fields per node

### show cluster conn count — Inline Stats Per-Node
- Summary line + per-node lines with different formats
- Summary lacks "most used" fields that per-node lines have
- Use optional groups or separate regex patterns

### Claude's Discretion
- Exact Value field names and regex patterns
- Number and grouping of plans within this phase
- Index abbreviation syntax choices
- Whether to use one plan per template or group templates

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- Phase 4 FTD templates provide cluster header patterns to copy
- v1.0 ASA show_asp_drop (row-based) and show_cpu_core provide direct adaptation patterns
- v1.0 ASA show_resource_usage provides resource usage parsing pattern

### Established Patterns
- Three-artifact contract: .textfsm + index entry + .raw/.yml fixture pair
- Filldown NODE + Required primary field prevents empty records
- Index ordering: longest filename first (CI-enforced)
- YAML fixture values quoted as strings

### Integration Points
- `ntc_templates/templates/index` — add entries in correct length-descending order
- `tests/cisco_ftd/{command}/` — fixture directories
- Source data: `/Users/phagen/src/get-asa-stats/ftd_device_responses.yaml`

</code_context>

<specifics>
## Specific Ideas

No specific requirements — infrastructure phase following established patterns from Phase 4 and v1.0.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope

</deferred>
