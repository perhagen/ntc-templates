---
phase: 07-ftd-complex-templates
plan: 01
subsystem: templates
tags: [textfsm, cisco-ftd, routing, cluster-health, load-monitor, wide-format, filldown]

# Dependency graph
requires:
  - phase: 04-ftd-foundation-templates
    provides: Filldown NODE pattern, cluster header regex, index ordering convention
  - phase: 05-ftd-tabular-templates
    provides: Filldown pattern with multi-state FSM, hyphenated filename convention
provides:
  - cisco_ftd_show_route template (zero-record cluster routing tables)
  - cisco_ftd_show_cluster_info_load-monitor template (unit metrics with dual intervals)
  - cisco_ftd_show_cluster_info_health template (wide-format health matrix)
affects: [07-02-crypto-accelerator]

# Tech tracking
tech-stack:
  added: []
  patterns: [wide-format matrix parsing with STATUS_0/1/2 columns, Filldown INTERVAL via regex capture on section headers, Required NETWORK for zero-record enforcement]

key-files:
  created:
    - ntc_templates/templates/cisco_ftd_show_route.textfsm
    - ntc_templates/templates/cisco_ftd_show_cluster_info_load-monitor.textfsm
    - ntc_templates/templates/cisco_ftd_show_cluster_info_health.textfsm
    - tests/cisco_ftd/show_route/cisco_ftd_show_route.raw
    - tests/cisco_ftd/show_route/cisco_ftd_show_route.yml
    - tests/cisco_ftd/show_cluster_info_load-monitor/cisco_ftd_show_cluster_info_load-monitor.raw
    - tests/cisco_ftd/show_cluster_info_load-monitor/cisco_ftd_show_cluster_info_load-monitor.yml
    - tests/cisco_ftd/show_cluster_info_health/cisco_ftd_show_cluster_info_health.raw
    - tests/cisco_ftd/show_cluster_info_health/cisco_ftd_show_cluster_info_health.yml
  modified:
    - ntc_templates/templates/index

key-decisions:
  - "Wide-format for health matrix: STATUS_0/1/2 columns instead of transposition (TextFSM limitation)"
  - "NAME captures first word only for multi-word entries: Unit overall -> NAME=Unit, Cluster overall -> NAME=Cluster"
  - "INTERVAL captured directly from header line via ^${INTERVAL}: regex pattern"

patterns-established:
  - "Wide-format matrix: Use STATUS_N columns when data has fixed column count per row"
  - "Overall row handling: Dedicate rules with ^${NAME}\\s+overall to capture NAME from multi-word entries"
  - "Zero-record templates: Value Required on key field prevents spurious records from legend/header lines"

requirements-completed: [FTD-16, FTD-17, FTD-18]

# Metrics
duration: 4min
completed: 2026-03-18
---

# Phase 7 Plan 1: FTD Complex Templates Summary

**Three complex FTD templates: show_route (zero-record routing tables with Filldown NODE), show_cluster_info_load-monitor (Filldown INTERVAL for 6 unit metric records), show_cluster_info_health (wide-format matrix with 8 health status records)**

## Performance

- **Duration:** 4 min
- **Started:** 2026-03-18T09:33:36Z
- **Completed:** 2026-03-18T09:37:58Z
- **Tasks:** 2
- **Files modified:** 10

## Accomplishments
- Created show_route template with Filldown NODE and Required NETWORK for zero-record enforcement on empty routing tables
- Created show_cluster_info_load-monitor with multi-state FSM and Filldown INTERVAL capturing 6 records across 2 interval sections
- Created show_cluster_info_health with wide-format matrix parsing producing 8 records (interfaces, services, unit/cluster overall)
- All 3 index entries added at correct filename-length-sorted positions (19 total cisco_ftd entries)
- Full test suite green: 4835 tests passing

## Task Commits

Each task was committed atomically:

1. **Task 1: Create templates with index entries** - `667f53b8` (feat)
2. **Task 2: Create test fixtures and validate** - `d3757033` (test)

## Files Created/Modified
- `ntc_templates/templates/cisco_ftd_show_route.textfsm` - Cluster-aware routing table parser, 0 records with empty tables
- `ntc_templates/templates/cisco_ftd_show_cluster_info_load-monitor.textfsm` - Interval-aware unit metric parser with 3-state FSM
- `ntc_templates/templates/cisco_ftd_show_cluster_info_health.textfsm` - Wide-format health matrix with interface and service states
- `ntc_templates/templates/index` - 3 new entries added (19 cisco_ftd total)
- `tests/cisco_ftd/show_route/cisco_ftd_show_route.raw` - Raw CLI output (3 empty routing tables)
- `tests/cisco_ftd/show_route/cisco_ftd_show_route.yml` - Empty parsed_sample
- `tests/cisco_ftd/show_cluster_info_load-monitor/cisco_ftd_show_cluster_info_load-monitor.raw` - Raw CLI output
- `tests/cisco_ftd/show_cluster_info_load-monitor/cisco_ftd_show_cluster_info_load-monitor.yml` - 6 records
- `tests/cisco_ftd/show_cluster_info_health/cisco_ftd_show_cluster_info_health.raw` - Raw CLI output
- `tests/cisco_ftd/show_cluster_info_health/cisco_ftd_show_cluster_info_health.yml` - 8 records

## Decisions Made
- Wide-format for health matrix: STATUS_0/1/2 columns instead of transposition (TextFSM cannot easily emit multiple records per input line)
- NAME captures first word only for multi-word entries: "Unit overall" -> NAME="Unit", "Cluster overall" -> NAME="Cluster" (using dedicated `^${NAME}\s+overall` rules)
- INTERVAL captured directly from header line via `^${INTERVAL}:` regex pattern where INTERVAL regex `(\S+.*)` matches both "Last interval" and "Average of last 30 intervals"
- load-monitor and health templates have no NODE field (they are native cluster commands, not cluster-exec)

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed health template Required NAME not captured in overall rules**
- **Found during:** Task 1 (template creation)
- **Issue:** Original template had dedicated rules for "Unit overall" and "Cluster overall" that did not capture NAME via `${NAME}`, causing Required NAME to suppress the Record
- **Fix:** Changed rules to `^${NAME}\s+overall\s+${STATUS_0}...` so NAME is captured ("Unit" or "Cluster") from the line
- **Files modified:** ntc_templates/templates/cisco_ftd_show_cluster_info_health.textfsm
- **Verification:** Template produces 8 records (was 6 before fix)
- **Committed in:** 667f53b8 (Task 1 commit)

---

**Total deviations:** 1 auto-fixed (1 bug)
**Impact on plan:** Essential fix for correctness. No scope creep.

## Issues Encountered
None beyond the auto-fixed deviation above.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- 3 of 4 complex templates complete
- show_crypto_accelerator_statistics remains (Plan 2) -- most complex template with 413 lines, 45+ Values, 10-12 states
- All established patterns (Filldown, wide-format, multi-state FSM) ready for reuse

---
*Phase: 07-ftd-complex-templates*
*Completed: 2026-03-18*

## Self-Check: PASSED

All 9 created files verified present. Both task commits (667f53b8, d3757033) verified in git log.
