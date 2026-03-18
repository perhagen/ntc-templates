---
phase: 02-upstream-template-replacements
plan: 02
subsystem: templates
tags: [textfsm, cisco-asa, show-asp-drop, show-interface, row-based, hardware-counters]

requires:
  - phase: 02-upstream-template-replacements
    provides: "Pattern for replacing upstream templates with ASA 9.8(4) fixtures (Plan 01)"
provides:
  - "Row-based show asp drop template (4 Values replacing 117)"
  - "Extended show interface template with 9 hardware counter fields (42 total Values)"
  - "ASA 9.8(4) fixtures for both show asp drop and show interface"
affects: [03-pipe-filtered-commands]

tech-stack:
  added: []
  patterns: ["Row-based TextFSM with Filldown for section tracking", "Alternate rules for truncated reason codes"]

key-files:
  created:
    - tests/cisco_asa/show_asp_drop/cisco_asa_show_asp_drop_asa984.raw
    - tests/cisco_asa/show_asp_drop/cisco_asa_show_asp_drop_asa984.yml
    - tests/cisco_asa/show_interface/cisco_asa_show_interface_asa984.raw
    - tests/cisco_asa/show_interface/cisco_asa_show_interface_asa984.yml
  modified:
    - ntc_templates/templates/cisco_asa_show_asp_drop.textfsm
    - ntc_templates/templates/cisco_asa_show_interface.textfsm
    - tests/cisco_asa/show_asp_drop/cisco_asa_show_asp_drop.yml
    - tests/cisco_asa/show_asp_drop/cisco_asa_show_asp_drop2.yml
    - tests/cisco_asa/show_interface/cisco_asa_show_interface.yml
    - tests/cisco_asa/show_interface/cisco_asa_show_interface1.yml
    - tests/cisco_asa/show_interface/cisco_asa_show_interface2.yml
    - tests/cisco_asa/show_interface/cisco_asa_show_interface3.yml
    - tests/cisco_asa/show_interface/cisco_asa_show_interface4.yml
    - tests/cisco_asa/show_interface/cisco_asa_show_interface5.yml
    - tests/cisco_asa/show_interface/cisco_asa_show_interface_10gig.yml
    - tests/cisco_asa/show_interface/cisco_asa_show_interface_po.yml
    - tests/cisco_asa/show_interface/cisco_asa_show_interface_tun.yml
    - tests/cisco_asa/show_interface/cisco_asa_show_interface_vlans.yml

key-decisions:
  - "Added alternate rule for truncated reason codes (np-socket-lock-failu without closing paren)"
  - "Anchored section header rules with end-of-line to prevent 'Flow drop:' in descriptions from matching"
  - "Fixed Traffic Statistics regex to allow empty zone name for unassigned interfaces"

patterns-established:
  - "Row-based TextFSM: Filldown SECTION + Required fields for per-row records"
  - "Alternate rules to handle truncated terminal output gracefully"

requirements-completed: [TMPL-08, TMPL-09]

duration: 6min
completed: 2026-03-18
---

# Phase 2 Plan 02: Show ASP Drop and Show Interface Summary

**Row-based show asp drop (4 Values, 14 lines replacing 117 Values, 244 lines) and show interface extended with 9 hardware counter fields (42 total Values), all 14 fixtures passing**

## Performance

- **Duration:** 6 min
- **Started:** 2026-03-18T05:51:43Z
- **Completed:** 2026-03-18T05:57:51Z
- **Tasks:** 2
- **Files modified:** 18

## Accomplishments
- Completely replaced 117-column flat asp_drop template with 4-Value row-based design using Filldown SECTION
- Extended show_interface from 33 to 42 Values with INPUT_PACKETS, INPUT_BYTES, OUTPUT_PACKETS, OUTPUT_BYTES, NO_BUFFER, INPUT_ERRORS, CRC, OUTPUT_ERRORS, COLLISIONS
- Added ASA 9.8(4) raw fixtures for both templates with comprehensive edge cases
- Regenerated all 13 upstream fixture YAML files for new schemas
- Full test suite (4751 tests) passes with zero regressions

## Task Commits

Each task was committed atomically:

1. **Task 1: Replace show asp drop with row-based template** - `735c7163` (feat)
2. **Task 2: Extend show interface with hardware counter fields** - `339b8859` (feat)

## Files Created/Modified
- `ntc_templates/templates/cisco_asa_show_asp_drop.textfsm` - Row-based redesign: 4 Values (SECTION, REASON_DESCRIPTION, REASON_CODE, COUNT)
- `ntc_templates/templates/cisco_asa_show_interface.textfsm` - Added 9 hardware counter Values and capturing rules
- `tests/cisco_asa/show_asp_drop/cisco_asa_show_asp_drop_asa984.raw` - ASA 9.8(4) fixture with tricky "Flow drop:" in description
- `tests/cisco_asa/show_asp_drop/cisco_asa_show_asp_drop_asa984.yml` - 6 records
- `tests/cisco_asa/show_asp_drop/cisco_asa_show_asp_drop.yml` - Regenerated: 93 records in new row-based schema
- `tests/cisco_asa/show_asp_drop/cisco_asa_show_asp_drop2.yml` - Regenerated: 54 records in new row-based schema
- `tests/cisco_asa/show_interface/cisco_asa_show_interface_asa984.raw` - Two 10G interfaces with tx hangs
- `tests/cisco_asa/show_interface/cisco_asa_show_interface_asa984.yml` - 2 records with all 42 fields
- `tests/cisco_asa/show_interface/*.yml` (10 files) - All updated with 9 new hardware counter fields

## Decisions Made
- Added alternate TextFSM rule for truncated reason codes (upstream data has "np-socket-lock-failu" without closing paren due to line-length truncation)
- Anchored section header rules with `\s*$$` (end-of-line) to prevent "Flow drop: Dest route lookup failed" from being misidentified as a section header
- Changed Traffic Statistics regex from `.+?` to `.*?` inside quotes to handle empty zone names on unassigned interfaces

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Truncated reason code handling**
- **Found during:** Task 1 (asp_drop template)
- **Issue:** Upstream raw data contains "np-socket-lock-failu" without closing paren, causing Error on parse
- **Fix:** Added alternate rule without closing paren: `^\s+${REASON_DESCRIPTION}\s+\(${REASON_CODE}\s+${COUNT}\s*$$`
- **Files modified:** ntc_templates/templates/cisco_asa_show_asp_drop.textfsm
- **Verification:** All 3 asp_drop fixtures parse correctly
- **Committed in:** 735c7163 (Task 1 commit)

**2. [Rule 1 - Bug] Section header matching mid-line**
- **Found during:** Task 1 (asp_drop template)
- **Issue:** Second section header rule lacked end-of-line anchor, causing "Flow drop: Dest route lookup failed" to match as section header
- **Fix:** Added `\s*$$` anchor to the SECTION capture rule
- **Files modified:** ntc_templates/templates/cisco_asa_show_asp_drop.textfsm
- **Verification:** Mock fixture correctly parses tricky line as Frame section record
- **Committed in:** 735c7163 (Task 1 commit)

**3. [Rule 1 - Bug] Indented "Last clearing" lines**
- **Found during:** Task 1 (asp_drop template)
- **Issue:** Mock data has indented "Last clearing:" line; plan template only matched at line start
- **Fix:** Changed `^Last\s+clearing:` to `^\s*Last\s+clearing:`
- **Files modified:** ntc_templates/templates/cisco_asa_show_asp_drop.textfsm
- **Verification:** ASA 9.8(4) fixture parses without error
- **Committed in:** 735c7163 (Task 1 commit)

**4. [Rule 1 - Bug] Empty zone name in Traffic Statistics**
- **Found during:** Task 2 (show_interface template)
- **Issue:** ASA 9.8(4) interfaces have empty zone names (""), but regex required `.+?` (at least 1 char)
- **Fix:** Changed `".+?"` to `".*?"` in Traffic Statistics rule
- **Files modified:** ntc_templates/templates/cisco_asa_show_interface.textfsm
- **Verification:** ASA 9.8(4) fixture parses both interfaces correctly
- **Committed in:** 339b8859 (Task 2 commit)

---

**Total deviations:** 4 auto-fixed (4 Rule 1 bugs)
**Impact on plan:** All auto-fixes necessary for correctness against actual device output. No scope creep.

## Issues Encountered
None beyond the auto-fixed deviations above.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Phase 2 complete: all 4 upstream template replacements delivered (show version, show resource usage, show asp drop, show interface)
- Ready for Phase 3: pipe-filtered commands (show traffic, show resource usage detail)
- All 4751 tests passing with zero regressions

---
*Phase: 02-upstream-template-replacements*
*Completed: 2026-03-18*
