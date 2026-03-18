---
phase: 02-upstream-template-replacements
plan: 01
subsystem: templates
tags: [textfsm, cisco-asa, show-version, show-resource-usage]

requires:
  - phase: 01-simple-new-templates
    provides: test infrastructure and .venv setup
provides:
  - Replacement show_version template with MEM_SIZE, ASA_EXTRA, FIREWALL_MODE fields
  - show_resource_usage template with leading-whitespace fix
  - ASA 9.8(4) test fixtures for both commands
affects: [02-upstream-template-replacements]

tech-stack:
  added: []
  patterns: [split hardware line into model + mem_size + asa_extra for granular parsing]

key-files:
  created:
    - tests/cisco_asa/show_resource_usage/cisco_asa_show_resource_usage2.raw
    - tests/cisco_asa/show_resource_usage/cisco_asa_show_resource_usage2.yml
    - tests/cisco_asa/show_version/cisco_asa_show_version_asa984.raw
    - tests/cisco_asa/show_version/cisco_asa_show_version_asa984.yml
  modified:
    - ntc_templates/templates/cisco_asa_show_resource_usage.textfsm
    - ntc_templates/templates/cisco_asa_show_version.textfsm
    - tests/cisco_asa/show_version/cisco_asa_show_version1.yml
    - tests/cisco_asa/show_version/cisco_asa_show_version2.yml
    - tests/cisco_asa/show_version/cisco_asa_show_version3.yml
    - tests/cisco_asa/show_version/cisco_asa_show_version4.yml

key-decisions:
  - "Added \\s* to resource_usage Start_record regex to handle leading whitespace in ASA 9.8(4) output"
  - "Split Hardware line into HARDWARE (model only) + MEM_SIZE + ASA_EXTRA for granular field access"

patterns-established:
  - "Hardware line split: more-specific regex first (with RAM/CPU), fallback for model-only second"

requirements-completed: [TMPL-06, TMPL-07]

duration: 3min
completed: 2026-03-18
---

# Phase 2 Plan 1: Upstream Template Replacements (show_resource_usage + show_version) Summary

**Extended show_version with MEM_SIZE/ASA_EXTRA/FIREWALL_MODE fields and fixed show_resource_usage leading-whitespace parsing for ASA 9.8(4) output**

## Performance

- **Duration:** 3 min
- **Started:** 2026-03-18T05:46:02Z
- **Completed:** 2026-03-18T05:49:14Z
- **Tasks:** 2
- **Files modified:** 10

## Accomplishments
- show_resource_usage template handles leading-whitespace resource names from ASA 9.8(4) output
- show_version template extended with MEM_SIZE, ASA_EXTRA, FIREWALL_MODE Values for granular hardware parsing
- All 7 fixture tests pass (2 resource_usage + 5 version) plus index ordering test

## Task Commits

Each task was committed atomically:

1. **Task 1: Validate and add ASA 9.8(4) fixture for show resource usage** - `bb00b9cc` (feat)
2. **Task 2: Replace show version template with extended fields and add ASA 9.8(4) fixture** - `08ed275b` (feat)

## Files Created/Modified
- `ntc_templates/templates/cisco_asa_show_resource_usage.textfsm` - Added \s* prefix for leading-whitespace resource names
- `ntc_templates/templates/cisco_asa_show_version.textfsm` - Added MEM_SIZE, ASA_EXTRA, FIREWALL_MODE Values and split Hardware line parsing
- `tests/cisco_asa/show_resource_usage/cisco_asa_show_resource_usage2.raw` - ASA 9.8(4) raw fixture (4 resource rows)
- `tests/cisco_asa/show_resource_usage/cisco_asa_show_resource_usage2.yml` - Expected parse output for ASA 9.8(4) resource usage
- `tests/cisco_asa/show_version/cisco_asa_show_version_asa984.raw` - ASA 9.8(4) raw fixture for show version
- `tests/cisco_asa/show_version/cisco_asa_show_version_asa984.yml` - Expected parse output for ASA 9.8(4) show version
- `tests/cisco_asa/show_version/cisco_asa_show_version1.yml` - Updated with mem_size, asa_extra, firewall_mode fields
- `tests/cisco_asa/show_version/cisco_asa_show_version2.yml` - Updated with mem_size, asa_extra, firewall_mode fields
- `tests/cisco_asa/show_version/cisco_asa_show_version3.yml` - Updated with mem_size, asa_extra, firewall_mode fields
- `tests/cisco_asa/show_version/cisco_asa_show_version4.yml` - Updated with mem_size, asa_extra, firewall_mode fields

## Decisions Made
- Added `\s*` to show_resource_usage Start_record regex because ASA 9.8(4) output has leading space on resource lines
- Split Hardware line into separate captures (HARDWARE=model, MEM_SIZE=RAM, ASA_EXTRA=CPU info) rather than keeping as single string, to enable granular field access in get-asa-stats

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed leading whitespace in show_resource_usage template**
- **Found during:** Task 1 (show resource usage fixture)
- **Issue:** Existing template regex `^${RESOURCE}` matched leading-space lines but included whitespace in RESOURCE value
- **Fix:** Changed to `^\s*${RESOURCE}` to trim leading whitespace before capture
- **Files modified:** ntc_templates/templates/cisco_asa_show_resource_usage.textfsm
- **Verification:** Template now captures "Conns" not " Conns"; both fixtures pass
- **Committed in:** bb00b9cc (Task 1 commit)

---

**Total deviations:** 1 auto-fixed (1 bug fix)
**Impact on plan:** Auto-fix was anticipated by the plan as a contingency. No scope creep.

## Issues Encountered
None

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- TMPL-06 and TMPL-07 requirements complete
- Ready for Plan 02 (remaining upstream template replacements)

---
*Phase: 02-upstream-template-replacements*
*Completed: 2026-03-18*
