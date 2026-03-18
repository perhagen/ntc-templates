---
phase: 04-ftd-foundation-templates
plan: 02
subsystem: templates
tags: [textfsm, cisco_ftd, cluster, filldown, summary-per-node]

requires:
  - phase: 04-ftd-foundation-templates/01
    provides: Standard cluster header pattern, Filldown NODE, non-greedy regex
provides:
  - show_cluster_cpu_usage template (summary+per-node pattern)
  - show_cluster_memory template (summary+per-node pattern)
  - 2 index entries for cluster CPU and memory commands
  - 2 test fixture pairs (4 records each)
affects: [phase-05, phase-06, phase-07]

tech-stack:
  added: []
  patterns: [summary-per-node-cluster, usage-summary-header]

key-files:
  created:
    - ntc_templates/templates/cisco_ftd_show_cluster_cpu_usage.textfsm
    - ntc_templates/templates/cisco_ftd_show_cluster_memory.textfsm
    - tests/cisco_ftd/show_cluster_cpu_usage/cisco_ftd_show_cluster_cpu_usage.raw
    - tests/cisco_ftd/show_cluster_cpu_usage/cisco_ftd_show_cluster_cpu_usage.yml
    - tests/cisco_ftd/show_cluster_memory/cisco_ftd_show_cluster_memory.raw
    - tests/cisco_ftd/show_cluster_memory/cisco_ftd_show_cluster_memory.yml
  modified:
    - ntc_templates/templates/index

key-decisions:
  - "Summary header uses same NODE Filldown as standard cluster header — both without Continue"
  - "CPU regex uses [Uu]tilization to handle case variants (FTD uses capital U)"
  - "Memory template records on Total memory line as last field per block"

patterns-established:
  - "Summary+per-node pattern: ^Usage\\s+Summary\\s+In\\s+${NODE}:\\*+ header sets NODE='Cluster', then standard cluster header sets per-node NODE"
  - "Both header rules (summary and per-node) use no Continue, consistent with 04-01 findings"

requirements-completed: [FTD-03, FTD-04, FTD-INFR-02, FTD-INFR-03, FTD-INFR-04, FTD-INFR-05]

duration: 3min
completed: 2026-03-18
---

# Phase 4 Plan 2: Cluster CPU and Memory Templates Summary

**Two FTD cluster templates (show_cluster_cpu_usage, show_cluster_memory) implementing summary+per-node pattern with Filldown NODE capturing "Cluster" summary and 3 per-node blocks**

## Performance

- **Duration:** 3 min
- **Started:** 2026-03-18T08:06:28Z
- **Completed:** 2026-03-18T08:09:47Z
- **Tasks:** 2
- **Files modified:** 7

## Accomplishments
- Created show_cluster_cpu_usage template with summary+per-node cluster pattern
- Created show_cluster_memory template with free/used/total memory capture per block
- Added 2 index entries (deferred from Plan 01) in correct length-descending order
- Created 2 test fixture pairs producing 4 records each (1 Cluster summary + 3 per-node)
- All 4783 tests passing, full Phase 4 complete with 5 FTD templates

## Task Commits

Each task was committed atomically:

1. **Task 1: Create show_cluster_cpu_usage and show_cluster_memory templates** - `146d193c` (feat)
2. **Task 2: Create test fixtures and run full Phase 4 validation** - `f34d3136` (feat)

## Files Created/Modified
- `ntc_templates/templates/cisco_ftd_show_cluster_cpu_usage.textfsm` - Summary+per-node CPU utilization (5sec/1min/5min)
- `ntc_templates/templates/cisco_ftd_show_cluster_memory.textfsm` - Summary+per-node memory (free/used/total with percentages)
- `ntc_templates/templates/index` - 2 new cisco_ftd entries for cluster_cpu_usage and cluster_memory
- `tests/cisco_ftd/show_cluster_cpu_usage/*.raw, *.yml` - CPU usage fixture pair (4 records)
- `tests/cisco_ftd/show_cluster_memory/*.raw, *.yml` - Memory fixture pair (4 records)

## Decisions Made
- Summary header `^Usage\s+Summary\s+In\s+${NODE}:\*+` uses same NODE Filldown Value as standard cluster header, both without `-> Continue` (consistent with 04-01 findings)
- CPU regex uses `[Uu]tilization` case-insensitive match for robustness; actual FTD output uses capital "U"
- Memory template records on `Total memory` line (last data field per block), with separator `^-+\s+-+` rule for the visual divider between Used and Total

## Deviations from Plan

None - plan executed as written. The key lessons from Plan 01 (no Continue on headers, non-greedy NODE) were already incorporated into this plan's template designs.

## Issues Encountered
None.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- All 5 Phase 4 foundation templates complete with fixtures and index entries
- Summary+per-node pattern validated and ready for reuse in later phases
- Phase 5 (Tabular templates) can proceed with established patterns

## Self-Check: PASSED

All 7 files verified present. Both task commits (146d193c, f34d3136) verified in git history.

---
*Phase: 04-ftd-foundation-templates*
*Completed: 2026-03-18*
