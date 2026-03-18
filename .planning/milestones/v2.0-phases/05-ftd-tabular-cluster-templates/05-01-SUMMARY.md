---
phase: 05-ftd-tabular-cluster-templates
plan: 01
subsystem: templates
tags: [textfsm, cisco_ftd, cluster, filldown, tabular]

# Dependency graph
requires:
  - phase: 04-ftd-foundation-templates
    provides: "Filldown NODE pattern, cluster header regex, index ordering conventions"
provides:
  - "show_cpu_core template (28 cores x 3 nodes tabular parsing)"
  - "show_asp_drop template (Filldown SECTION with Continue pattern)"
  - "show_cluster_resource_usage template (summary+per-node resource parsing)"
affects: [05-02-PLAN, 06-ftd-multi-section-templates]

# Tech tracking
tech-stack:
  added: []
  patterns: ["Filldown SECTION with Continue on section header", "N/A and unlimited in resource fields"]

key-files:
  created:
    - ntc_templates/templates/cisco_ftd_show_cpu_core.textfsm
    - ntc_templates/templates/cisco_ftd_show_asp_drop.textfsm
    - ntc_templates/templates/cisco_ftd_show_cluster_resource_usage.textfsm
    - tests/cisco_ftd/show_cpu_core/cisco_ftd_show_cpu_core.raw
    - tests/cisco_ftd/show_cpu_core/cisco_ftd_show_cpu_core.yml
    - tests/cisco_ftd/show_asp_drop/cisco_ftd_show_asp_drop.raw
    - tests/cisco_ftd/show_asp_drop/cisco_ftd_show_asp_drop.yml
    - tests/cisco_ftd/show_cluster_resource_usage/cisco_ftd_show_cluster_resource_usage.raw
    - tests/cisco_ftd/show_cluster_resource_usage/cisco_ftd_show_cluster_resource_usage.yml
  modified:
    - ntc_templates/templates/index

key-decisions:
  - "CPU values use [\\d.]+ regex for decimal percentages like 14.2%"
  - "PEAK and LIMIT use \\S+ to handle N/A and unlimited values"
  - "show_asp_drop uses Continue on section header same as cisco_asa_show_asp_drop pattern"

patterns-established:
  - "Filldown SECTION with Continue: section header matched twice (Continue then capture)"
  - "Mixed-type field values: \\S+ regex for fields containing both numeric and text values"

requirements-completed: [FTD-06, FTD-07, FTD-08]

# Metrics
duration: 3min
completed: 2026-03-18
---

# Phase 5 Plan 1: Tabular Cluster Templates Summary

**Three FTD tabular templates: show_cpu_core (84 records), show_asp_drop (7 records with Filldown SECTION), show_cluster_resource_usage (34 summary+per-node records)**

## Performance

- **Duration:** 3 min
- **Started:** 2026-03-18T08:30:27Z
- **Completed:** 2026-03-18T08:33:17Z
- **Tasks:** 2
- **Files modified:** 10

## Accomplishments
- show_cpu_core parses 28 cores x 3 nodes with decimal CPU percentages
- show_asp_drop uses Filldown NODE + Filldown SECTION, empty Flow drop sections produce no records
- show_cluster_resource_usage handles summary (NODE=Cluster) and per-node sections with N/A and unlimited values
- All 38 cisco_ftd tests passing (125 new records across 3 fixtures)

## Task Commits

Each task was committed atomically:

1. **Task 1: Create show_cpu_core, show_asp_drop, and show_cluster_resource_usage templates** - `60640e03` (feat)
2. **Task 2: Create test fixtures, add index entries, and validate** - `e0eb6a22` (feat)

## Files Created/Modified
- `ntc_templates/templates/cisco_ftd_show_cpu_core.textfsm` - Tabular per-node CPU core parsing with decimal values
- `ntc_templates/templates/cisco_ftd_show_asp_drop.textfsm` - Row-based ASP drop parsing with Filldown SECTION
- `ntc_templates/templates/cisco_ftd_show_cluster_resource_usage.textfsm` - Summary+per-node resource usage parsing
- `tests/cisco_ftd/show_cpu_core/` - 84-record fixture pair
- `tests/cisco_ftd/show_asp_drop/` - 7-record fixture pair
- `tests/cisco_ftd/show_cluster_resource_usage/` - 34-record fixture pair
- `ntc_templates/templates/index` - 3 new cisco_ftd entries in correct length-descending order

## Decisions Made
- CPU values use `[\d.]+` regex because FTD output includes decimals like `14.2%` (ASA cpu_core uses integers)
- PEAK uses `(\S+)` to match both numeric values and "N/A"
- LIMIT uses `(\S+)` to match both numeric values and "unlimited"
- show_asp_drop reuses Continue pattern from cisco_asa_show_asp_drop but adds Filldown NODE for cluster

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- 8 of 9 cisco_ftd templates now complete (Phase 4: 5, Phase 5: 3 new)
- Phase 5 Plan 2 ready: show_cluster_info (3 remaining tabular templates)
- Filldown SECTION pattern established for reuse in multi-section templates

---
*Phase: 05-ftd-tabular-cluster-templates*
*Completed: 2026-03-18*

## Self-Check: PASSED

All 10 created files verified. Both task commits (60640e03, e0eb6a22) confirmed in git log.
