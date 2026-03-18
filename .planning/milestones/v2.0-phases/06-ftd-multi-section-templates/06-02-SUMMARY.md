---
phase: 06-ftd-multi-section-templates
plan: 02
subsystem: templates
tags: [textfsm, cisco-ftd, interface, traffic-drop, filldown, pipe-filter]

# Dependency graph
requires:
  - phase: 06-ftd-multi-section-templates
    provides: Filldown NODE pattern, index ordering, fixture format with parsed_sample key
provides:
  - show_interface template (3 records, 27 fields per node with Filldown NODE)
  - show_traffic_drop template (12 records, 2 fields, pipe-filtered)
  - 2 index entries correctly sorted by filename length
affects: [07-ftd-complex-templates]

# Tech tracking
tech-stack:
  added: []
  patterns: [ASA-to-FTD adaptation with NODE added and fields simplified, pipe-filtered command without cluster headers]

key-files:
  created:
    - ntc_templates/templates/cisco_ftd_show_interface.textfsm
    - ntc_templates/templates/cisco_ftd_show_traffic_drop.textfsm
    - tests/cisco_ftd/show_interface/cisco_ftd_show_interface.raw
    - tests/cisco_ftd/show_interface/cisco_ftd_show_interface.yml
    - tests/cisco_ftd/show_traffic_drop/cisco_ftd_show_traffic_drop.raw
    - tests/cisco_ftd/show_traffic_drop/cisco_ftd_show_traffic_drop.yml
  modified:
    - ntc_templates/templates/index

key-decisions:
  - "BANDWIDTH and DELAY capture digits only (no units) per project convention, unlike ASA template"
  - "show_traffic_drop has no NODE or cluster header rules since pipe-filtered output has no per-node sections"
  - "show_interface uses \\s+ throughout for mixed tab/space FTD output indentation"

patterns-established:
  - "ASA-to-FTD adaptation: add Filldown NODE, simplify fields (remove tunnel/duplex/speed/hardware-errors), use \\s+ for mixed indentation"
  - "Pipe-filtered templates: no cluster headers, no NODE field, simple paired-line Record pattern"

requirements-completed: [FTD-14, FTD-15]

# Metrics
duration: 3min
completed: 2026-03-18
---

# Phase 6 Plan 2: Interface and Traffic Drop Templates Summary

**show_interface (3 records x 27 fields with Filldown NODE) and show_traffic_drop (12 paired drop rate records) completing Phase 6**

## Performance

- **Duration:** 3 min
- **Started:** 2026-03-18T09:06:59Z
- **Completed:** 2026-03-18T09:10:12Z
- **Tasks:** 2
- **Files modified:** 7

## Accomplishments
- show_interface template adapted from ASA with Filldown NODE added, simplified to 27 fields (removed tunnel, duplex, speed, hardware error counters)
- show_traffic_drop template parses 12 paired 1min/5min drop rate lines from pipe-filtered output
- Both templates registered in index at correct filename-length-sorted positions
- Full test suite passes: 4823 tests, 0 failures, 16 cisco_ftd templates validated

## Task Commits

Each task was committed atomically:

1. **Task 1: Create show_interface and show_traffic_drop templates with index entries and fixtures** - `2b2ff963` (feat)
2. **Task 2: Full suite validation and index order verification** - read-only validation, no commit needed

## Files Created/Modified
- `ntc_templates/templates/cisco_ftd_show_interface.textfsm` - Filldown NODE + 26 additional Value fields with Record on 5min drop rate
- `ntc_templates/templates/cisco_ftd_show_traffic_drop.textfsm` - 2 Value fields (DROP_RATE_1MIN, Required DROP_RATE_5MIN) with paired-line Record
- `ntc_templates/templates/index` - 2 new entries: show_traffic_drop (no cluster exec), show_interface (optional cluster exec)
- `tests/cisco_ftd/show_interface/cisco_ftd_show_interface.raw` - 49-line source output (3 nodes, port-channel 10)
- `tests/cisco_ftd/show_interface/cisco_ftd_show_interface.yml` - 3 records with all 27 fields
- `tests/cisco_ftd/show_traffic_drop/cisco_ftd_show_traffic_drop.raw` - 24-line pipe-filtered drop rate output
- `tests/cisco_ftd/show_traffic_drop/cisco_ftd_show_traffic_drop.yml` - 12 records with 2 fields each

## Decisions Made
- BANDWIDTH and DELAY capture `\d+` only (no unit strings) per project convention, differing from ASA template's `\d+\s+\S+`
- show_traffic_drop omits NODE and cluster header rules entirely since pipe-filtered output has no per-node sections
- Used `\s+` throughout show_interface template to handle FTD's mixed tab and space indentation

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Phase 6 complete: all 4 templates (show_snort_statistics, show_asp_inspect-dp_snort, show_interface, show_traffic_drop) created and validated
- 16 cisco_ftd templates total (12 from phases 3-5 + 4 from phase 6)
- Phase 7 (complex templates) can proceed with all established patterns proven

## Self-Check: PASSED

All 6 created files verified present. Commit 2b2ff963 verified in git log.

---
*Phase: 06-ftd-multi-section-templates*
*Completed: 2026-03-18*
