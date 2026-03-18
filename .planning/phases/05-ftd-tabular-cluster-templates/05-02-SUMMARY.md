---
phase: 05-ftd-tabular-cluster-templates
plan: 02
subsystem: templates
tags: [textfsm, cisco_ftd, cluster, tabular, packet-distribution, tls-offload, conn-count]

# Dependency graph
requires:
  - phase: 05-ftd-tabular-cluster-templates
    provides: "Filldown NODE pattern, index ordering with 9 cisco_ftd entries"
provides:
  - "show_cluster_info_packet-distribution template (3 records, no Filldown NODE)"
  - "show_snort_tls-offload_tracker template (3 records, 14 key-value fields per node)"
  - "show_cluster_conn_count template (4 records, summary+per-node with varying fields)"
affects: [06-ftd-multi-section-templates]

# Tech tracking
tech-stack:
  added: []
  patterns: ["Hyphenated CLI commands preserved in template/fixture filenames", "Summary record with empty string fields for missing columns"]

key-files:
  created:
    - ntc_templates/templates/cisco_ftd_show_cluster_info_packet-distribution.textfsm
    - ntc_templates/templates/cisco_ftd_show_snort_tls-offload_tracker.textfsm
    - ntc_templates/templates/cisco_ftd_show_cluster_conn_count.textfsm
    - tests/cisco_ftd/show_cluster_info_packet-distribution/cisco_ftd_show_cluster_info_packet-distribution.raw
    - tests/cisco_ftd/show_cluster_info_packet-distribution/cisco_ftd_show_cluster_info_packet-distribution.yml
    - tests/cisco_ftd/show_snort_tls-offload_tracker/cisco_ftd_show_snort_tls-offload_tracker.raw
    - tests/cisco_ftd/show_snort_tls-offload_tracker/cisco_ftd_show_snort_tls-offload_tracker.yml
    - tests/cisco_ftd/show_cluster_conn_count/cisco_ftd_show_cluster_conn_count.raw
    - tests/cisco_ftd/show_cluster_conn_count/cisco_ftd_show_cluster_conn_count.yml
  modified:
    - ntc_templates/templates/index

key-decisions:
  - "Hyphenated CLI commands (packet-distribution, tls-offload) must use hyphens in template/fixture filenames for test framework command derivation"
  - "Summary record in conn_count uses empty strings for most_used fields not present in cluster-wide aggregate line"
  - "show_cluster_info_packet-distribution uses UNIT field instead of NODE (cluster-native command)"

patterns-established:
  - "Hyphen preservation: CLI hyphens in command names must be preserved in filenames, not converted to underscores"
  - "Key-value per-node flattening: 14 counters per node section collapsed into single record with Record on last field"

requirements-completed: [FTD-09, FTD-10, FTD-11]

# Metrics
duration: 5min
completed: 2026-03-18
---

# Phase 5 Plan 2: Remaining Tabular Cluster Templates Summary

**Three FTD tabular templates: show_cluster_info_packet-distribution (3 records), show_snort_tls-offload_tracker (3 records x 14 fields), show_cluster_conn_count (4 records with summary+per-node)**

## Performance

- **Duration:** 5 min
- **Started:** 2026-03-18T08:36:29Z
- **Completed:** 2026-03-18T08:41:21Z
- **Tasks:** 2
- **Files modified:** 10

## Accomplishments
- show_cluster_info_packet-distribution parses simple 4-field table without Filldown NODE (UNIT serves as identifier)
- show_snort_tls-offload_tracker flattens 14 key-value fields per node into single records with annotation handling
- show_cluster_conn_count handles both summary (no most_used) and per-node (with most_used) line formats
- All 4807 tests passing with 12 cisco_ftd index entries in correct length-descending order
- Phase 5 complete: 6 tabular cluster templates producing 135 total records

## Task Commits

Each task was committed atomically:

1. **Task 1: Create show_cluster_info_packet-distribution, show_snort_tls-offload_tracker, and show_cluster_conn_count templates** - `df6f1487` (feat)
2. **Task 2: Create test fixtures, add index entries, and validate** - `f26ce9b3` (feat)

## Files Created/Modified
- `ntc_templates/templates/cisco_ftd_show_cluster_info_packet-distribution.textfsm` - Simple table parsing with UNIT field
- `ntc_templates/templates/cisco_ftd_show_snort_tls-offload_tracker.textfsm` - Key-value per-node with 14 counter fields
- `ntc_templates/templates/cisco_ftd_show_cluster_conn_count.textfsm` - Summary+per-node with varying field counts
- `tests/cisco_ftd/show_cluster_info_packet-distribution/` - 3-record fixture pair
- `tests/cisco_ftd/show_snort_tls-offload_tracker/` - 3-record fixture pair
- `tests/cisco_ftd/show_cluster_conn_count/` - 4-record fixture pair
- `ntc_templates/templates/index` - 3 new cisco_ftd entries (12 total)

## Decisions Made
- Hyphenated CLI commands (packet-distribution, tls-offload) must use hyphens in template and fixture filenames because the test framework derives the command from the filename by converting underscores to spaces while preserving hyphens
- show_cluster_info_packet-distribution uses UNIT field (not NODE) since it is a cluster-native command where UNIT is the identifier
- Summary record in show_cluster_conn_count has empty strings for all most_used fields since the cluster-wide aggregate line omits them

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Renamed template/fixture files to use hyphens for hyphenated CLI commands**
- **Found during:** Task 2 (test validation)
- **Issue:** Plan used underscores (e.g., `show_cluster_info_packet_distribution`) but CLI commands contain hyphens. Test framework derives command from filename, converting underscores to spaces, so `packet_distribution` became `packet distribution` instead of `packet-distribution`
- **Fix:** Renamed template files and fixture directories/files to preserve hyphens (e.g., `cisco_ftd_show_cluster_info_packet-distribution.textfsm`)
- **Files modified:** 3 template files, 6 fixture files, index
- **Verification:** Full test suite passes (4807 tests)
- **Committed in:** f26ce9b3 (Task 2 commit)

---

**Total deviations:** 1 auto-fixed (1 bug)
**Impact on plan:** Filename convention fix required for test framework compatibility. No scope creep.

## Issues Encountered
None beyond the filename deviation above.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- All 12 cisco_ftd templates complete (Phase 4: 6, Phase 5: 6)
- Phase 5 complete with all FTD-06 through FTD-11 requirements addressed
- Ready for Phase 6: FTD multi-section templates

---
*Phase: 05-ftd-tabular-cluster-templates*
*Completed: 2026-03-18*

## Self-Check: PASSED

All 9 created files verified. Both task commits (df6f1487, f26ce9b3) confirmed in git log.
