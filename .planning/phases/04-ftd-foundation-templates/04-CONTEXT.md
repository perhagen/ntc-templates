# Phase 4: FTD Foundation Templates - Context

**Gathered:** 2026-03-18
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase delivers five new cisco_ftd TextFSM templates for basic FTD commands (show time, show version, show cluster cpu usage, show cluster memory, show crypto accelerator usage), along with their index entries and test fixtures. It establishes the cluster-aware parsing patterns (Filldown NODE, bracket headers, summary+per-node blocks) that all subsequent FTD phases build on.

</domain>

<decisions>
## Implementation Decisions

### Cluster Header Patterns
- Standard cluster header: `^\s*(\S+?)(?:\(LOCAL\))?:\*{5,}` — captures node name, strips (LOCAL) suffix
- Bracket header (show version): `^-{5,}\[\s*(\S+)\s*\]-{5,}` — captures node name from bracket format
- Summary block header: `Usage Summary In Cluster:\*+` — skip or capture as pseudo-node "Cluster"
- All cluster-aware templates use `Value Filldown NODE`

### Template Naming
- Drop "cluster exec" from template names — it's a transport prefix, not command identity
- Template files: `cisco_ftd_show_{command}.textfsm` with underscores replacing spaces
- Index regex handles optional `cluster exec` prefix via `(?:cl[[uster]]\s+e[[xec]]\s+)?`

### show cluster cpu usage / show cluster memory — Summary + Per-Node
- Both have "Usage Summary In Cluster:" block followed by per-node blocks
- Capture summary as a record with NODE="Cluster" (or skip — Claude's discretion)
- Per-node records use standard cluster header pattern

### Source Data
- All test fixtures derived from ftd_device_responses.yaml at `/Users/phagen/src/get-asa-stats/ftd_device_responses.yaml`
- Platform: FP3140, 3-node cluster, FTD v7.2.3
- Node names: fp3140-1 (LOCAL/control), fp3140-2, fp3140-3

### Claude's Discretion
- Exact Value field names and regex patterns (following ntc-templates conventions)
- Whether summary blocks produce records or are skipped
- Number and grouping of plans within this phase
- Index abbreviation syntax choices

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- cisco_ftd already registered in OS_CHOICES — 1 existing template (show_vpn-sessiondb_anyconnect)
- 2 shared ASA/FTD templates (show_arp, ping) in index
- tests/cisco_ftd/ directory exists with 3 fixture pairs
- v1.0 ASA templates provide regex pattern examples for similar commands (show_cpu, show_memory, show_version)

### Established Patterns
- Three-artifact contract: .textfsm + index entry + .raw/.yml fixture pair
- Template naming: `cisco_ftd_{command}.textfsm`
- Index ordering: longest filename first within platform group (CI-enforced)
- YAML fixture values quoted as strings
- v1.0 patterns: Filldown for multi-block, Required for row identity, EOF for single-record

### Integration Points
- `ntc_templates/templates/index` — add entries with correct ordering
- `tests/cisco_ftd/{command}/` — fixture directories
- Existing test framework auto-discovers new templates

</code_context>

<specifics>
## Specific Ideas

No specific requirements — infrastructure phase following research decisions from .planning/research/

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope

</deferred>
