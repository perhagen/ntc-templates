---
phase: 03-pipe-filtered-command-variants
plan: 01
subsystem: templates
tags: [textfsm, cisco-asa, pipe-filter, synthetic-command]

requires:
  - phase: 01-simple-new-templates
    provides: "TextFSM template conventions and test fixture patterns"
  - phase: 02-upstream-template-replacements
    provides: "show_resource_usage tabular pattern and index ordering conventions"
provides:
  - "show_traffic_drop single-record EOF template"
  - "show_resource_usage_detail_memory tabular multi-row template"
  - "Synthetic command name index entries for pipe-filtered commands"
affects: [03-pipe-filtered-command-variants]

tech-stack:
  added: []
  patterns: ["synthetic command naming for pipe-filtered ASA commands"]

key-files:
  created:
    - ntc_templates/templates/cisco_asa_show_traffic_drop.textfsm
    - ntc_templates/templates/cisco_asa_show_resource_usage_detail_memory.textfsm
    - tests/cisco_asa/show_traffic_drop/cisco_asa_show_traffic_drop.raw
    - tests/cisco_asa/show_traffic_drop/cisco_asa_show_traffic_drop.yml
    - tests/cisco_asa/show_resource_usage_detail_memory/cisco_asa_show_resource_usage_detail_memory.raw
    - tests/cisco_asa/show_resource_usage_detail_memory/cisco_asa_show_resource_usage_detail_memory.yml
  modified:
    - ntc_templates/templates/index

key-decisions:
  - "Omitted S = System line rule from detail_memory template since pipe-filtered output excludes it"
  - "Placed detail_memory index entry (line 216) before generic resource_usage (line 233) for first-match semantics"

patterns-established:
  - "Synthetic command naming: pipe-filtered commands use descriptive names (show_traffic_drop instead of show_traffic_|_i_drop)"

requirements-completed: [TMPL-10, TMPL-12]

duration: 2min
completed: 2026-03-18
---

# Phase 3 Plan 1: Pipe-Filtered Command Templates Summary

**Two synthetic-named templates (show_traffic_drop, show_resource_usage_detail_memory) with index entries and test fixtures for pipe-filtered ASA commands**

## Performance

- **Duration:** 2 min
- **Started:** 2026-03-18T06:27:41Z
- **Completed:** 2026-03-18T06:29:44Z
- **Tasks:** 2
- **Files modified:** 7

## Accomplishments
- Created show_traffic_drop single-record EOF template parsing drop rate and total dropped
- Created show_resource_usage_detail_memory tabular template parsing memory rows per context
- Both synthetic command names resolve through index lookup without pipe characters
- show_resource_usage_detail_memory correctly placed before show_resource_usage for first-match semantics

## Task Commits

Each task was committed atomically:

1. **Task 1: Create show_traffic_drop template, index entry, and test fixtures** - `6efdf798` (feat)
2. **Task 2: Create show_resource_usage_detail_memory template, index entry, and test fixtures** - `4b62f13f` (feat)

## Files Created/Modified
- `ntc_templates/templates/cisco_asa_show_traffic_drop.textfsm` - Single-record EOF template for drop rate and total dropped
- `ntc_templates/templates/cisco_asa_show_resource_usage_detail_memory.textfsm` - Tabular multi-row template for memory resource rows
- `ntc_templates/templates/index` - Two new index entries with synthetic command abbreviation patterns
- `tests/cisco_asa/show_traffic_drop/cisco_asa_show_traffic_drop.raw` - Mock device output for traffic drop
- `tests/cisco_asa/show_traffic_drop/cisco_asa_show_traffic_drop.yml` - Expected parsed output fixture
- `tests/cisco_asa/show_resource_usage_detail_memory/cisco_asa_show_resource_usage_detail_memory.raw` - Mock device output for memory resource usage
- `tests/cisco_asa/show_resource_usage_detail_memory/cisco_asa_show_resource_usage_detail_memory.yml` - Expected parsed output fixture (2 records)

## Decisions Made
- Omitted the `^S\s+=\s+System:` rule from detail_memory template since pipe-filtered output never includes that line
- Placed detail_memory index entry at line 216 (51-char filename) before generic resource_usage at line 233 (37-char filename) ensuring first-match semantics

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Two of three pipe-filtered templates complete
- show_traffic template (Plan 02) is the remaining pipe-filtered command
- Synthetic naming pattern validated end-to-end

## Self-Check: PASSED

All 7 files verified present. Both task commits (6efdf798, 4b62f13f) verified in git log.

---
*Phase: 03-pipe-filtered-command-variants*
*Completed: 2026-03-18*
