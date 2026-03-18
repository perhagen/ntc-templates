# Phase 7: FTD Complex Templates - Context

**Gathered:** 2026-03-18
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase delivers four cisco_ftd TextFSM templates for FTD commands with novel parsing challenges: show route (routing tables per node), show cluster info load-monitor (unit mapping + interval tables), show cluster info health (member mapping + health matrices), and show crypto accelerator statistics (deeply nested hierarchical output with 30+ fields).

</domain>

<decisions>
## Implementation Decisions

### Cluster Parsing Patterns (from Phases 4-6)
- Standard cluster header: `^\s*(\S+?)(?:\(LOCAL\))?:\*{5,}` with `Value Filldown NODE`
- No `-> Continue` on cluster header rules
- Non-greedy `\S+?` for NODE to strip (LOCAL) suffix
- Hyphenated CLI commands use hyphens in filenames
- "cluster exec" dropped from template names (handled via index regex)

### show route — Routing Tables Per Node
- Standard routing table format with route codes legend
- Per-node blocks with standard cluster headers
- May have empty routing tables ("Gateway of last resort" but no routes) — zero records is valid
- Fields: NODE + standard routing table fields (PROTOCOL, TYPE, NETWORK, MASK, etc.)

### show cluster info load-monitor — Unit Mapping + Interval Tables
- Two sections: "Last interval" and "Average of last 30 intervals"
- Each has unit-to-ID mapping then metric tables
- Need Filldown INTERVAL to distinguish sections
- Complex multi-state FSM

### show cluster info health — Matrix Format (Most Complex)
- Member mapping section (ID to name)
- Interface health matrix (columns are node IDs)
- Service health matrix
- Overall cluster health status
- Most complex parsing challenge — may need creative transposition approach

### show crypto accelerator statistics — Deeply Nested Hierarchical
- ~140 lines per node, ~420 total
- Nested [Section] headers within per-node blocks
- 30+ counter fields across capabilities, global stats, per-accelerator stats
- Consider simplified template if full parsing too complex

### Claude's Discretion
- Exact Value field names and regex patterns
- Number and grouping of plans
- Whether to simplify show_crypto_accelerator_statistics (subset of fields vs all)
- Transposition approach for show_cluster_info_health matrix
- Whether show_cluster_info_load_monitor produces per-unit or per-metric records

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- Phase 4-6 FTD templates provide all cluster header patterns
- show_cluster_info_packet-distribution (Phase 5) provides cluster info command pattern
- Multi-state FSM patterns proven in Phases 4-6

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

No specific requirements — infrastructure phase. These are the most complex templates in the milestone.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope

</deferred>
