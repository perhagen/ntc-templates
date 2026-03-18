---
phase: 01-simple-new-templates
plan: 01
subsystem: infra
tags: [textfsm, cisco-asa, ntc-templates, pytest]

# Dependency graph
requires: []
provides:
  - "TextFSM templates for cisco_asa show cpu, show conn count, show clock"
  - "Test fixtures (.raw + .yml) for three templates"
  - "Index entries for three templates in correct sort order"
  - "Working .venv with pytest for test execution"
affects: [01-simple-new-templates]

# Tech tracking
tech-stack:
  added: []
  patterns: [single-record-textfsm-template, three-artifact-contract]

key-files:
  created:
    - ntc_templates/templates/cisco_asa_show_cpu.textfsm
    - ntc_templates/templates/cisco_asa_show_conn_count.textfsm
    - ntc_templates/templates/cisco_asa_show_clock.textfsm
    - tests/cisco_asa/show_cpu/cisco_asa_show_cpu.raw
    - tests/cisco_asa/show_cpu/cisco_asa_show_cpu.yml
    - tests/cisco_asa/show_conn_count/cisco_asa_show_conn_count.raw
    - tests/cisco_asa/show_conn_count/cisco_asa_show_conn_count.yml
    - tests/cisco_asa/show_clock/cisco_asa_show_clock.raw
    - tests/cisco_asa/show_clock/cisco_asa_show_clock.yml
  modified:
    - ntc_templates/templates/index

key-decisions:
  - "Created .venv with python3 to work around broken poetry venv (python 3.11 symlink missing)"

patterns-established:
  - "Single-record TextFSM template: Value declarations, single regex line, blank line handler, Error catch-all, no Record action"
  - "Three-artifact contract: template file + index entry + test fixtures (.raw + .yml)"
  - "YAML fixtures: all values quoted as strings, keys are lowercase Value names"

requirements-completed: [TMPL-01, TMPL-02, TMPL-03, INFR-01, INFR-02, INFR-03]

# Metrics
duration: 3min
completed: 2026-03-17
---

# Phase 1 Plan 1: Simple New Templates (Batch 1) Summary

**Three single-record TextFSM templates (show cpu, show conn count, show clock) with index entries and test fixtures, all passing pytest**

## Performance

- **Duration:** 3 min
- **Started:** 2026-03-18T05:11:18Z
- **Completed:** 2026-03-18T05:14:07Z
- **Tasks:** 2
- **Files modified:** 10

## Accomplishments
- Three TextFSM templates created following single-record pattern (no Record action, EOF emission)
- Six test fixture files created (3 .raw from mock device output, 3 .yml with string-quoted values)
- Three index entries inserted at correct positions (descending cmd length, ascending alphabetical for ties)
- All tests pass: index ordering, fixture existence, and structured data parsing

## Task Commits

Each task was committed atomically:

1. **Task 1: Create three single-record TextFSM templates** - `aca3b8bf` (feat)
2. **Task 2: Create test fixtures and add index entries** - `6b740b10` (feat)

## Files Created/Modified
- `ntc_templates/templates/cisco_asa_show_cpu.textfsm` - Parses CPU_5SEC, CPU_1MIN, CPU_5MIN
- `ntc_templates/templates/cisco_asa_show_conn_count.textfsm` - Parses CURRENT, MOST_USED
- `ntc_templates/templates/cisco_asa_show_clock.textfsm` - Parses TIME, TIMEZONE, DAY_OF_WEEK, MONTH, DAY, YEAR
- `ntc_templates/templates/index` - Three new entries at correct sort positions
- `tests/cisco_asa/show_cpu/cisco_asa_show_cpu.raw` - Raw CLI output fixture
- `tests/cisco_asa/show_cpu/cisco_asa_show_cpu.yml` - Expected parsed output
- `tests/cisco_asa/show_conn_count/cisco_asa_show_conn_count.raw` - Raw CLI output fixture
- `tests/cisco_asa/show_conn_count/cisco_asa_show_conn_count.yml` - Expected parsed output
- `tests/cisco_asa/show_clock/cisco_asa_show_clock.raw` - Raw CLI output fixture
- `tests/cisco_asa/show_clock/cisco_asa_show_clock.yml` - Expected parsed output

## Decisions Made
- Created local .venv with python3.14 to work around broken poetry environment (python 3.11 symlink missing from Homebrew upgrade). This is a pragmatic fix that does not affect the project's poetry configuration.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Fixed broken poetry environment by creating local .venv**
- **Found during:** Task 2 (test verification)
- **Issue:** Poetry venv references Python 3.11 from deleted Homebrew cellar path; `poetry run pytest` fails with dyld library not loaded error
- **Fix:** Created .venv with `python3 -m venv .venv`, installed project in editable mode with `pip install -e ".[dev]"`, plus pytest and pyyaml
- **Files modified:** None committed (.venv is gitignored)
- **Verification:** All pytest commands run successfully through `.venv/bin/pytest`
- **Committed in:** N/A (runtime environment only)

---

**Total deviations:** 1 auto-fixed (1 blocking)
**Impact on plan:** Necessary to run any tests. No scope creep.

## Issues Encountered
- Poetry broken due to stale Python 3.11 symlink -- resolved by creating local .venv with current Python 3.14

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Three-artifact workflow validated: template + index entry + test fixtures
- Ready for Plan 2 (show memory + show cpu core templates)
- .venv available for continued test execution

---
*Phase: 01-simple-new-templates*
*Completed: 2026-03-17*

## Self-Check: PASSED

All 10 created files verified present. Both task commits (aca3b8bf, 6b740b10) verified in git log.
