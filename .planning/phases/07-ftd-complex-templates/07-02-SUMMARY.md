---
phase: 07-ftd-complex-templates
plan: 02
subsystem: templates
tags: [textfsm, cisco-ftd, crypto, accelerator, multi-state-fsm, filldown, offload]

# Dependency graph
requires:
  - phase: 04-ftd-foundation-templates
    provides: Filldown NODE pattern, cluster header regex, index ordering convention
  - phase: 07-ftd-complex-templates plan 01
    provides: Index with 19 cisco_ftd entries, wide-format and multi-state patterns
provides:
  - cisco_ftd_show_crypto_accelerator_statistics template (most complex FTD template)
  - 20 total cisco_ftd templates completing v2.0 FTD milestone
affects: []

# Tech tracking
tech-stack:
  added: []
  patterns: [multi-state FSM with 15 states for hierarchical nested data, per-accelerator Record with Filldown node/capability/global fields, software vs hardware accelerator path branching via OffloadInput/OffloadOutput states]

key-files:
  created:
    - ntc_templates/templates/cisco_ftd_show_crypto_accelerator_statistics.textfsm
    - tests/cisco_ftd/show_crypto_accelerator_statistics/cisco_ftd_show_crypto_accelerator_statistics.raw
    - tests/cisco_ftd/show_crypto_accelerator_statistics/cisco_ftd_show_crypto_accelerator_statistics.yml
  modified:
    - ntc_templates/templates/index

key-decisions:
  - "Section header rules use ^\\ s* prefix to handle variable indentation in nested bracket headers"
  - "HMAC -> Record Start transition emits record and returns to Start for next accelerator or node"
  - "57 Values total (14 Filldown + 1 Required + 42 per-accelerator) across 15 FSM states"

patterns-established:
  - "Nested bracket headers: Use ^\\s*\\[ prefix for section transitions when data has variable indent levels"
  - "Path branching: AccelOutput transitions to OffloadInput (hardware) or DH (software) based on next section header"
  - "Record cycle: HMAC -> Record Start allows Start state to handle both next accelerator and next node cluster header"

requirements-completed: [FTD-19]

# Metrics
duration: 5min
completed: 2026-03-18
---

# Phase 7 Plan 2: Crypto Accelerator Statistics Summary

**57-value multi-state TextFSM template (15 states) for show_crypto_accelerator_statistics producing 6 per-accelerator records with Filldown NODE/Capability/Global fields and hardware/software accelerator path branching**

## Performance

- **Duration:** 5 min
- **Started:** 2026-03-18T09:40:43Z
- **Completed:** 2026-03-18T09:45:46Z
- **Tasks:** 2
- **Files modified:** 4

## Accomplishments
- Created the most complex FTD template with 57 Values across 15 FSM states handling deeply nested hierarchical crypto statistics
- Path branching between software accelerators (no Offload sections) and hardware accelerators (with Offloaded Input/Output sections)
- 6-record fixture (3 nodes x 2 accelerators) with correct Filldown propagation verified
- All 20 cisco_ftd templates complete, fulfilling v2.0 FTD Cluster Templates milestone
- Full test suite green: 4839 tests passing

## Task Commits

Each task was committed atomically:

1. **Task 1: Create template and index entry** - `7d6744b7` (feat)
2. **Task 2: Create test fixtures and validate** - `815acc0a` (test)

## Files Created/Modified
- `ntc_templates/templates/cisco_ftd_show_crypto_accelerator_statistics.textfsm` - 57-value, 15-state multi-state FSM for per-accelerator crypto statistics
- `ntc_templates/templates/index` - 20th cisco_ftd entry at correct length-sorted position (52 chars)
- `tests/cisco_ftd/show_crypto_accelerator_statistics/cisco_ftd_show_crypto_accelerator_statistics.raw` - 412-line raw CLI output across 3 cluster nodes
- `tests/cisco_ftd/show_crypto_accelerator_statistics/cisco_ftd_show_crypto_accelerator_statistics.yml` - 6 records with all 57 fields

## Decisions Made
- Section header bracket rules need `^\s*` prefix (not just `^\[`) because nested section headers have variable indentation after YAML block scalar indent stripping
- HMAC state uses `-> Record Start` to emit record and return to Start, where both `[Accelerator N]` and cluster header rules handle the next section
- 57 Values (plan specified 45+): 14 Filldown, 1 Required, 42 per-accelerator -- captures all fields from both software and hardware accelerator sections

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed section header whitespace matching in all sub-states**
- **Found during:** Task 2 (fixture creation and template validation)
- **Issue:** Template section header transitions used `^\[` which fails when bracket headers have leading whitespace (e.g., `   [Input statistics]` with 3-space indent)
- **Fix:** Changed all section header transition rules from `^\[` to `^\s*\[` across all 15 states
- **Files modified:** ntc_templates/templates/cisco_ftd_show_crypto_accelerator_statistics.textfsm
- **Verification:** Template produces 6 records (was 1 before fix), all fields correctly populated
- **Committed in:** 815acc0a (Task 2 commit)

---

**Total deviations:** 1 auto-fixed (1 bug)
**Impact on plan:** Essential fix for correctness. Template was non-functional without whitespace handling. No scope creep.

## Issues Encountered
None beyond the auto-fixed deviation above.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- All 20 cisco_ftd templates complete (FTD-01 through FTD-19 plus shared port-channel)
- v2.0 FTD Cluster Templates milestone fully delivered
- 4839 tests passing across entire template library

---
*Phase: 07-ftd-complex-templates*
*Completed: 2026-03-18*

## Self-Check: PASSED

All 3 created files verified present. Both task commits (7d6744b7, 815acc0a) verified in git log.
