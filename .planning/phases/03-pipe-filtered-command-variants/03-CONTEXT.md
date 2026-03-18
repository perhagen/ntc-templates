# Phase 3: Pipe-Filtered Command Variants - Context

**Gathered:** 2026-03-18
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase delivers three TextFSM templates for pipe-filtered ASA commands using synthetic command names. The actual commands use `| i` (include) filters, but templates are registered under clean synthetic names since the ntc-templates framework cannot handle pipe characters in template names, directory names, or index entries. This completes full get-asa-stats template coverage.

</domain>

<decisions>
## Implementation Decisions

### Synthetic Command Naming
- `show resource usage detail | i Resource|memory` → synthetic: `show resource usage detail memory`
- `show traffic | i 1 minute|Data|side` → synthetic: `show traffic summary`
- `show traffic | i drop` → synthetic: `show traffic drop`
- Template files: `cisco_asa_show_resource_usage_detail_memory.textfsm`, `cisco_asa_show_traffic_summary.textfsm`, `cisco_asa_show_traffic_drop.textfsm`
- The get-asa-stats caller invokes `parse_output()` with the synthetic name, not the actual pipe-filtered command
- Validate with one end-to-end `parse_output()` call before building all three

### show traffic drop — Simple Single-Record
- Two fields: DROP_RATE, TOTAL_DROPPED
- Single record at EOF (no `-> Record` action needed)
- Simplest of the three — build first to validate synthetic naming approach

### show traffic summary — Filldown Pattern
- Fields: INTERFACE (Filldown), DIRECTION, INPUT_RATE, OUTPUT_RATE or similar traffic stats
- `Value Filldown INTERFACE` carries the interface name to the `out` direction line that omits it
- Each direction line emits a record via `-> Record`
- Most unusual parsing pattern in the project — test carefully

### show resource usage detail memory — Separate Template
- Create a new independent template, not an alias to show_resource_usage
- Fields match the filtered output: RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT per row
- Tabular multi-row pattern (same as show_resource_usage but for filtered subset)

### Claude's Discretion
- Exact regex patterns for all templates
- Index entry abbreviation breakpoints (following existing ASA patterns)
- How to structure the Filldown state machine for show_traffic_summary
- Whether to include additional fields beyond the minimum for each template

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Mock Data (Source of Truth)
- `/Users/phagen/src/get-asa-stats/mock_device_responses.yaml` — ASA 9.8(4) CLI output for all 12 commands; contains the pipe-filtered command output

### Research
- `.planning/research/FEATURES.md` — Per-command field specifications for all three pipe-filtered commands
- `.planning/research/ARCHITECTURE.md` — Synthetic naming approach, template/index/test structure
- `.planning/research/PITFALLS.md` — Pipe-filtered naming risks, Filldown pattern for show_traffic_summary, Record misuse for show_traffic_drop
- `.planning/research/SUMMARY.md` — Phase 3 rationale, build order, validation approach

### Prior Phase Patterns
- `.planning/phases/01-simple-new-templates/01-CONTEXT.md` — Three-artifact workflow established
- `.planning/phases/02-upstream-template-replacements/02-CONTEXT.md` — Template replacement patterns, backward compatibility approach

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- Phase 1 and 2 templates demonstrate all needed patterns (single-block, multi-row, Filldown)
- `cisco_asa_show_resource_usage.textfsm` is a reference for the `show resource usage detail memory` template structure
- `.venv` with python3.14 for test execution
- Index file already has 49 cisco_asa entries — insertion positions calculated by filename length

### Established Patterns
- Three-artifact contract: template + index entry + test fixture pair
- Index ordering: longest filename first within platform group
- All YAML fixture values quoted as strings
- `Value Required` on primary identifier field for multi-record templates

### Integration Points
- Templates go in `ntc_templates/templates/`
- New index entries needed for all three synthetic command names
- Test fixtures in `tests/cisco_asa/show_resource_usage_detail_memory/`, `tests/cisco_asa/show_traffic_summary/`, `tests/cisco_asa/show_traffic_drop/`

</code_context>

<specifics>
## Specific Ideas

- Build show_traffic_drop first (simplest) to validate the synthetic naming approach end-to-end
- Then show_resource_usage_detail_memory (tabular, familiar pattern)
- Finally show_traffic_summary (Filldown, most complex parsing pattern)

</specifics>

<deferred>
## Deferred Ideas

- FTD-specific templates (cisco_ftd platform) — new milestone after v1 completion

</deferred>

---

*Phase: 03-pipe-filtered-command-variants*
*Context gathered: 2026-03-18*
