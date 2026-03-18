---
phase: 04-ftd-foundation-templates
plan: 01
subsystem: templates
tags: [textfsm, cisco_ftd, cluster, filldown, textfsm-patterns]

requires:
  - phase: research
    provides: FTD command output analysis and template designs
provides:
  - show_time template (single-record, no cluster)
  - show_version template (bracket header, Filldown NODE)
  - show_crypto_accelerator_usage template (standard cluster header, Filldown NODE)
  - 3 index entries for Phase 4 templates
  - 3 test fixture pairs
affects: [04-02-PLAN, phase-05, phase-06, phase-07]

tech-stack:
  added: []
  patterns: [bracket-header-cluster, standard-cluster-header, filldown-node, non-greedy-node-capture]

key-files:
  created:
    - ntc_templates/templates/cisco_ftd_show_time.textfsm
    - ntc_templates/templates/cisco_ftd_show_version.textfsm
    - ntc_templates/templates/cisco_ftd_show_crypto_accelerator_usage.textfsm
    - tests/cisco_ftd/show_time/cisco_ftd_show_time.raw
    - tests/cisco_ftd/show_time/cisco_ftd_show_time.yml
    - tests/cisco_ftd/show_version/cisco_ftd_show_version.raw
    - tests/cisco_ftd/show_version/cisco_ftd_show_version.yml
    - tests/cisco_ftd/show_crypto_accelerator_usage/cisco_ftd_show_crypto_accelerator_usage.raw
    - tests/cisco_ftd/show_crypto_accelerator_usage/cisco_ftd_show_crypto_accelerator_usage.yml
  modified:
    - ntc_templates/templates/index

key-decisions:
  - "Remove -> Continue from header rules; TextFSM Continue causes subsequent Error catch-all to fire"
  - "Use non-greedy \\S+? for NODE Value in standard cluster header to strip (LOCAL) suffix"
  - "Defer cluster_cpu_usage and cluster_memory index entries to 04-02 (test framework requires fixtures for every index entry)"
  - "Alphabetical ordering within same-length commands: crypto_accelerator_usage before vpn-sessiondb_anyconnect"

patterns-established:
  - "Bracket header pattern: ^-+\\[\\s*${NODE}\\s*\\]-+ (no Continue, captures NODE from bracket-delimited headers)"
  - "Standard cluster header pattern: ^\\s*${NODE}(?:\\(LOCAL\\))?:\\*{5,} (no Continue, non-greedy NODE)"
  - "Single-record no-cluster pattern: Value declarations + regex matches + EOF emission (no Record action)"
  - "Index entries must accompany templates+fixtures; never add index entries without corresponding test fixtures"

requirements-completed: [FTD-01, FTD-02, FTD-05, FTD-INFR-01, FTD-INFR-02, FTD-INFR-03, FTD-INFR-05]

duration: 4min
completed: 2026-03-18
---

# Phase 4 Plan 1: Foundation Templates Summary

**Three FTD TextFSM templates (show_time, show_version, show_crypto_accelerator_usage) with bracket header and standard cluster header patterns using Filldown NODE**

## Performance

- **Duration:** 4 min
- **Started:** 2026-03-18T07:58:45Z
- **Completed:** 2026-03-18T08:03:32Z
- **Tasks:** 2
- **Files modified:** 10

## Accomplishments
- Created show_time template (single-record, no cluster awareness)
- Created show_version template with bracket header cluster pattern
- Created show_crypto_accelerator_usage template with standard cluster header pattern
- Added 3 index entries in correct length-descending alphabetical order
- Created 3 test fixture pairs with all values quoted as strings
- 18 cisco_ftd tests passing (up from 12)

## Task Commits

Each task was committed atomically:

1. **Task 1: Create show_time, show_version, and show_crypto_accelerator_usage templates** - `62e79e59` (feat)
2. **Task 2: Create test fixtures, add index entries, and validate** - `ec6785a3` (feat)

## Files Created/Modified
- `ntc_templates/templates/cisco_ftd_show_time.textfsm` - Single-record template for UTC/LOCALTIME
- `ntc_templates/templates/cisco_ftd_show_version.textfsm` - Bracket header template for version info
- `ntc_templates/templates/cisco_ftd_show_crypto_accelerator_usage.textfsm` - Standard cluster header template for crypto utilization
- `ntc_templates/templates/index` - 3 new cisco_ftd entries (reordered vpn-sessiondb alphabetically)
- `tests/cisco_ftd/show_time/*.raw, *.yml` - show_time fixture pair (1 record)
- `tests/cisco_ftd/show_version/*.raw, *.yml` - show_version fixture pair (1 record)
- `tests/cisco_ftd/show_crypto_accelerator_usage/*.raw, *.yml` - show_crypto_accelerator_usage fixture pair (3 records)

## Decisions Made
- Removed `-> Continue` from bracket and cluster header rules. TextFSM `Continue` causes the line to keep evaluating subsequent rules; since no other rule matches the header line, the `^. -> Error` catch-all fires. Without Continue, the header line is consumed and processing advances to the next input line.
- Used non-greedy `\S+?` for NODE Value regex in the standard cluster header template. Greedy `\S+` captures "fp3140-1(LOCAL)" including the suffix; non-greedy allows `(?:\(LOCAL\))?` to properly match and exclude it.
- Deferred cluster_cpu_usage and cluster_memory index entries to Plan 04-02. The test framework (`test_testcases_exists.py`) auto-discovers index entries and requires matching fixtures; adding entries without fixtures causes test failures.
- Reordered cisco_ftd index block: crypto_accelerator_usage before vpn-sessiondb_anyconnect (same command length, alphabetical order required by `test_index_order.py`).

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Removed -> Continue from bracket/cluster header rules**
- **Found during:** Task 2 (test validation)
- **Issue:** Plan specified `-> Continue` on header rules, but TextFSM Continue causes the line to continue evaluating subsequent rules, eventually hitting `^. -> Error`
- **Fix:** Removed `-> Continue` from both show_version bracket header and show_crypto_accelerator_usage cluster header rules
- **Files modified:** cisco_ftd_show_version.textfsm, cisco_ftd_show_crypto_accelerator_usage.textfsm
- **Verification:** All 18 cisco_ftd tests pass
- **Committed in:** ec6785a3 (Task 2 commit)

**2. [Rule 1 - Bug] Used non-greedy NODE regex to strip (LOCAL) suffix**
- **Found during:** Task 2 (test validation)
- **Issue:** Greedy `\S+` in NODE Value captured "fp3140-1(LOCAL)" instead of "fp3140-1"
- **Fix:** Changed Value declaration from `(\S+)` to `(\S+?)` in show_crypto_accelerator_usage template
- **Files modified:** cisco_ftd_show_crypto_accelerator_usage.textfsm
- **Verification:** NODE correctly captures "fp3140-1" without (LOCAL) suffix
- **Committed in:** ec6785a3 (Task 2 commit)

**3. [Rule 1 - Bug] Deferred 2 index entries to avoid test failures**
- **Found during:** Task 2 (test validation)
- **Issue:** Plan specified adding all 5 index entries, but test_testcases_exists.py requires fixtures for every indexed template
- **Fix:** Added only the 3 entries with templates+fixtures; deferred cluster_cpu_usage and cluster_memory to 04-02
- **Files modified:** ntc_templates/templates/index
- **Verification:** test_testcases_exists.py and test_index_order.py pass
- **Committed in:** ec6785a3 (Task 2 commit)

**4. [Rule 1 - Bug] Fixed index ordering for same-length commands**
- **Found during:** Task 2 (test validation)
- **Issue:** crypto_accelerator_usage and vpn-sessiondb_anyconnect have same command length (37 chars); test_index_order.py requires alphabetical order
- **Fix:** Placed crypto_accelerator_usage before vpn-sessiondb_anyconnect
- **Files modified:** ntc_templates/templates/index
- **Verification:** test_index_order.py passes
- **Committed in:** ec6785a3 (Task 2 commit)

---

**Total deviations:** 4 auto-fixed (4 bugs)
**Impact on plan:** All auto-fixes necessary for correctness. Deferred 2 index entries to 04-02 where their templates/fixtures will be created. No scope creep.

## Issues Encountered
None beyond the auto-fixed deviations above.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Three foundational parsing patterns established and tested
- Plan 04-02 ready to implement show_cluster_cpu_usage and show_cluster_memory (Summary + Per-Node pattern)
- Plan 04-02 must add its own 2 index entries (cluster_cpu_usage, cluster_memory) alongside templates and fixtures

---
*Phase: 04-ftd-foundation-templates*
*Completed: 2026-03-18*
