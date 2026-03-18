---
phase: 06-ftd-multi-section-templates
plan: 01
subsystem: templates
tags: [textfsm, cisco-ftd, snort, asp-inspect, cluster, filldown]

# Dependency graph
requires:
  - phase: 05-ftd-tabular-cluster-templates
    provides: Filldown NODE pattern, non-greedy regex, no-Continue rule, Value Required filtering
provides:
  - show_snort_statistics template (3 records, 18 fields per node)
  - show_asp_inspect-dp_snort template (96 records, 9 fields with Summary filtering)
  - 2 index entries correctly sorted by filename length
affects: [06-ftd-multi-section-templates]

# Tech tracking
tech-stack:
  added: []
  patterns: [single-record-per-node flattening for counter data, Required ID for Summary row filtering, CPU parenthetical regex extraction]

key-files:
  created:
    - ntc_templates/templates/cisco_ftd_show_snort_statistics.textfsm
    - ntc_templates/templates/cisco_ftd_show_asp_inspect-dp_snort.textfsm
    - tests/cisco_ftd/show_snort_statistics/cisco_ftd_show_snort_statistics.raw
    - tests/cisco_ftd/show_snort_statistics/cisco_ftd_show_snort_statistics.yml
    - tests/cisco_ftd/show_asp_inspect-dp_snort/cisco_ftd_show_asp_inspect-dp_snort.raw
    - tests/cisco_ftd/show_asp_inspect-dp_snort/cisco_ftd_show_asp_inspect-dp_snort.yml
  modified:
    - ntc_templates/templates/index

key-decisions:
  - "Single-record-per-node flattening for show_snort_statistics (17 unique counter names across 3 sections)"
  - "Value Required ID to filter Summary rows in show_asp_inspect-dp_snort (Summary lacks numeric ID)"
  - "CPU parenthetical extraction via regex handles variable whitespace in 58% ( 57%|  0%) format"

patterns-established:
  - "Counter-section flattening: when all counter names are unique across sections, flatten into single record per node"
  - "Required field filtering for summary rows: use Required on a field present in data rows but absent in summary"

requirements-completed: [FTD-12, FTD-13]

# Metrics
duration: 3min
completed: 2026-03-18
---

# Phase 6 Plan 1: Multi-Row Per-Node Templates Summary

**show_snort_statistics (3 records x 18 fields) and show_asp_inspect-dp_snort (96 records x 9 fields with Summary row filtering via Required ID)**

## Performance

- **Duration:** 3 min
- **Started:** 2026-03-18T09:01:00Z
- **Completed:** 2026-03-18T09:04:35Z
- **Tasks:** 2
- **Files modified:** 7

## Accomplishments
- show_snort_statistics template flattens 3 counter sections (Packet, Flow, Miscellaneous) into single record per node with 17 named counter fields
- show_asp_inspect-dp_snort template parses 32 snort instances per node (96 total) with CPU parenthetical extraction and Summary row filtering
- Both templates registered in index at correct sort positions by filename length
- All fixture validation tests pass (4 tests total)

## Task Commits

Each task was committed atomically:

1. **Task 1: Create show_snort_statistics template, index entry, and fixtures** - `0370b084` (feat)
2. **Task 2: Create show_asp_inspect-dp_snort template, index entry, and fixtures** - `e8184103` (feat)

## Files Created/Modified
- `ntc_templates/templates/cisco_ftd_show_snort_statistics.textfsm` - Filldown NODE + 17 counter Values with Record on last field
- `ntc_templates/templates/cisco_ftd_show_asp_inspect-dp_snort.textfsm` - Required ID + CPU parenthetical regex with skip rules for headers and Summary
- `ntc_templates/templates/index` - 2 new entries sorted by filename length
- `tests/cisco_ftd/show_snort_statistics/cisco_ftd_show_snort_statistics.raw` - 76-line source output (3 nodes)
- `tests/cisco_ftd/show_snort_statistics/cisco_ftd_show_snort_statistics.yml` - 3 records with all 18 fields
- `tests/cisco_ftd/show_asp_inspect-dp_snort/cisco_ftd_show_asp_inspect-dp_snort.raw` - 127-line source output (3 nodes)
- `tests/cisco_ftd/show_asp_inspect-dp_snort/cisco_ftd_show_asp_inspect-dp_snort.yml` - 96 records with all 9 fields

## Decisions Made
- Single-record-per-node for show_snort_statistics: all 17 counter names are unique across the 3 sections, so flattening into one record is more useful than SECTION/NAME/VALUE multi-record
- Value Required ID for show_asp_inspect-dp_snort: Summary rows lack a numeric ID field, making Required ID the cleanest filter
- CPU regex `(\d+)%\s+\(\s*(\d+)%\|\s*(\d+)%\)` handles variable whitespace inside parentheses

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed YAML fixture format to use parsed_sample key**
- **Found during:** Task 1
- **Issue:** Initial YAML fixture used bare list format; test framework expects `parsed_sample:` key wrapping the list
- **Fix:** Added `parsed_sample:` key to match existing fixture format (e.g., show_snort_tls-offload_tracker.yml)
- **Files modified:** tests/cisco_ftd/show_snort_statistics/cisco_ftd_show_snort_statistics.yml
- **Verification:** pytest passes with corrected format
- **Committed in:** 0370b084 (Task 1 commit)

---

**Total deviations:** 1 auto-fixed (1 bug)
**Impact on plan:** Minor format correction for test framework compatibility. No scope creep.

## Issues Encountered
None beyond the fixture format correction noted above.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Phase 6 Plan 2 (show_interface and show_traffic_drop) can proceed
- All established patterns (Filldown NODE, Required filtering, index ordering) proven and reusable

---
*Phase: 06-ftd-multi-section-templates*
*Completed: 2026-03-18*
