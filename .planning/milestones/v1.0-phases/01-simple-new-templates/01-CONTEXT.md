# Phase 1: Simple New Templates - Context

**Gathered:** 2026-03-17
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase delivers five new TextFSM templates for basic ASA health commands (show cpu, show conn count, show clock, show memory, show cpu core), along with their index entries and test fixtures. It establishes the three-artifact workflow for all subsequent phases.

</domain>

<decisions>
## Implementation Decisions

### Claude's Discretion
All implementation choices are at Claude's discretion — pure infrastructure phase. Template field names, regex patterns, index abbreviation syntax, and test fixture formatting follow ntc-templates conventions documented in `.planning/research/`.

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- Existing 44 cisco_asa templates in `ntc_templates/templates/` provide regex pattern examples
- `ntc_templates/templates/index` has existing cisco_asa entries showing abbreviation syntax
- Test framework in `tests/test_structured_data_against_parsed_reference_files.py` for validation

### Established Patterns
- Template naming: `cisco_asa_{command}.textfsm` with underscores replacing spaces
- Index ordering: longest template filename first within platform group
- Test fixtures: `.raw` + `.yml` pairs in `tests/cisco_asa/{command}/` directories
- All YAML values quoted as strings

### Integration Points
- Templates register in `ntc_templates/templates/index`
- Test fixtures go in `tests/cisco_asa/{command}/` directories
- Mock output from `/Users/phagen/src/get-asa-stats/mock_device_responses.yaml` serves as test data source

</code_context>

<specifics>
## Specific Ideas

No specific requirements — infrastructure phase following ntc-templates conventions.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

</deferred>
