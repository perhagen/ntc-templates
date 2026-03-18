# Phase 2: Upstream Template Replacements - Context

**Gathered:** 2026-03-18
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase replaces four existing upstream TextFSM templates with versions tuned to ASA 9.8(4) output: `show version`, `show resource usage`, `show asp drop`, and `show interface`. Each replacement overwrites the existing template file, updates test fixtures to match ASA 9.8(4) output, and must pass the full test suite including any retained upstream fixtures.

</domain>

<decisions>
## Implementation Decisions

### Backward Compatibility Strategy
- Replace existing upstream test fixtures with ASA 9.8(4) fixtures derived from mock_device_responses.yaml
- Attempt backward compatibility with existing upstream fixtures where feasible (especially `show interface` with 10 fixture variants)
- If a replacement template cannot parse an upstream fixture without excessive complexity, replace that fixture with an ASA 9.8(4) version
- Priority order: correctness for ASA 9.8(4) output > backward compatibility with upstream fixtures

### show asp drop — Row-Based Design
- Use row-based design: Value SECTION, Value REASON_DESCRIPTION, Value REASON_CODE, Value COUNT per drop reason row
- Do NOT preserve the upstream 117-column approach — it is brittle and version-dependent
- Two states needed: one for the section header (e.g., "Frame drop:"), one for individual drop reason lines
- Each drop reason emits one record via `-> Record`

### show interface — Field Scope
- Capture 20+ fields including traffic stats, rates, and hardware counters
- Must handle multi-block output with `-> Continue.Record` on interface header lines
- Test against all 10 existing upstream fixture types (regular, port-channel, tunnel, VLAN, 10gig)
- Rate fields (1 minute input/output rates) are the primary value for get-asa-stats

### show version — Extended Fields
- Table stakes: VERSION, UPTIME, HOSTNAME, HARDWARE, IMAGE
- Nice-to-have (include if present in mock data): SERIAL, MAX_INTF, USED_INTF, FIREWALL_MODE, FAILOVER, ASA_EXTRA, MEM_SIZE, FLASH_SIZE
- Use `Value List` for fields that may have multiple values (e.g., hardware serials)

### Claude's Discretion
- Exact regex patterns for all templates
- State machine design and transition logic
- Index entry abbreviation breakpoints (following existing ASA patterns)
- How to handle edge cases in upstream fixtures that don't match ASA 9.8(4) format

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Mock Data (Source of Truth)
- `/Users/phagen/src/get-asa-stats/mock_device_responses.yaml` — ASA 9.8(4) CLI output for all 12 commands; test fixture source

### Existing Templates (Being Replaced)
- `ntc_templates/templates/cisco_asa_show_version.textfsm` — Current upstream template
- `ntc_templates/templates/cisco_asa_show_resource_usage.textfsm` — Current upstream template
- `ntc_templates/templates/cisco_asa_show_asp_drop.textfsm` — Current upstream template (117-column design)
- `ntc_templates/templates/cisco_asa_show_interface.textfsm` — Current upstream template

### Existing Test Fixtures (May Be Replaced or Retained)
- `tests/cisco_asa/show_version/` — 4 fixture pairs
- `tests/cisco_asa/show_resource_usage/` — 1 fixture pair
- `tests/cisco_asa/show_asp_drop/` — 2 fixture pairs
- `tests/cisco_asa/show_interface/` — 10 fixture pairs (regular, port-channel, tunnel, VLAN, 10gig)

### Research
- `.planning/research/FEATURES.md` — Per-command field specifications
- `.planning/research/ARCHITECTURE.md` — Template/index/test structure
- `.planning/research/PITFALLS.md` — Index ordering, YAML quoting, backward compatibility risks
- `.planning/research/SUMMARY.md` — Phase 2 rationale and approach

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- Phase 1 templates (`show_cpu`, `show_conn_count`, `show_clock`, `show_memory`, `show_cpu_core`) demonstrate validated patterns for single-block and multi-record templates
- Existing index entries for all 4 upstream templates — may need abbreviation adjustments but positions are established
- `.venv` with python3.14 created in Phase 1 for test execution

### Established Patterns
- Three-artifact contract: template + index entry + test fixture pair
- Index ordering: longest filename first within platform group
- All YAML fixture values quoted as strings
- `Value Required` on primary identifier field for multi-record templates
- Phase 1 proved the development/test workflow works end-to-end

### Integration Points
- Templates overwrite existing files in `ntc_templates/templates/`
- Index entries already exist — may need field/abbreviation updates but not new insertions
- Test fixtures in `tests/cisco_asa/{command}/` — existing fixtures may be replaced or augmented

</code_context>

<specifics>
## Specific Ideas

- `show resource usage` upstream template may already be adequate — evaluate before rewriting
- `show interface` is the most complex template (multi-section, Continue.Record, 10 existing fixtures) — tackle last
- `show asp drop` row-based design is strongly preferred over upstream's column approach per research findings

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

</deferred>

---

*Phase: 02-upstream-template-replacements*
*Context gathered: 2026-03-18*
