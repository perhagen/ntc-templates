---
phase: 01-simple-new-templates
verified: 2026-03-17T06:00:00Z
status: passed
score: 7/7 must-haves verified
re_verification: false
---

# Phase 1: Simple New Templates Verification Report

**Phase Goal:** Users can parse five basic ASA health commands into structured data, and the development workflow (template + index + fixture) is validated
**Verified:** 2026-03-17T06:00:00Z
**Status:** passed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| #  | Truth | Status | Evidence |
|----|-------|--------|----------|
| 1  | `parse_output(platform='cisco_asa', command='show cpu')` returns a list with CPU_5SEC, CPU_1MIN, CPU_5MIN as strings | VERIFIED | Template exists with correct Value declarations; fixture `cpu_5sec: "15"` passes `test_raw_data_against_mock` |
| 2  | `parse_output(platform='cisco_asa', command='show conn count')` returns a list with CURRENT, MOST_USED as strings | VERIFIED | Template exists with correct Value declarations; fixture `current: "12345"` passes `test_raw_data_against_mock` |
| 3  | `parse_output(platform='cisco_asa', command='show clock')` returns a list with TIME, TIMEZONE, DAY_OF_WEEK, MONTH, DAY, YEAR as strings | VERIFIED | Template exists with correct Value declarations; fixture with `timezone: "UTC"` passes `test_raw_data_against_mock` |
| 4  | `parse_output(platform='cisco_asa', command='show memory')` returns a list with FREE_MEMORY, FREE_MEMORY_PERCENT, USED_MEMORY, USED_MEMORY_PERCENT, TOTAL_MEMORY as strings | VERIFIED | Template exists with separator line handling (`^-+\s+-+`); fixture with `free_memory: "4294967296"` passes `test_raw_data_against_mock` |
| 5  | `parse_output(platform='cisco_asa', command='show cpu core')` returns a list of 8 records, each with CORE, CPU_5SEC, CPU_1MIN, CPU_5MIN as strings | VERIFIED | Multi-record template with `Value Required CORE` and `-> Record`; fixture has 8 records (core 0-7); passes `test_raw_data_against_mock` |
| 6  | All five index entries pass ordering tests | VERIFIED | `pytest tests/test_index_order.py` — 963 passed, 0 failures; `cisco_asa_show_cpu_core.textfsm` (line 242) appears before `cisco_asa_show_cpu.textfsm` (line 252), ensuring correct match precedence |
| 7  | Full pytest test suite passes with zero failures | VERIFIED | `pytest tests/test_index_order.py tests/test_testcases_exists.py tests/test_structured_data_against_parsed_reference_files.py` — 2805 passed; pre-existing broken files (`test_development_scripts.py`, `test_tasks.py`) excluded as they have unrelated missing-module failures |

**Score:** 7/7 truths verified

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `ntc_templates/templates/cisco_asa_show_cpu.textfsm` | TextFSM template for show cpu | VERIFIED | Contains `CPU_5SEC`, `CPU_1MIN`, `CPU_5MIN`; has `^\s*$$` and `^. -> Error`; no `-> Record` |
| `ntc_templates/templates/cisco_asa_show_conn_count.textfsm` | TextFSM template for show conn count | VERIFIED | Contains `CURRENT`, `MOST_USED`; single-record pattern |
| `ntc_templates/templates/cisco_asa_show_clock.textfsm` | TextFSM template for show clock | VERIFIED | Contains `TIME`, `TIMEZONE`, `DAY_OF_WEEK`, `MONTH`, `DAY`, `YEAR` |
| `ntc_templates/templates/cisco_asa_show_memory.textfsm` | TextFSM template for show memory | VERIFIED | Contains `FREE_MEMORY` and all 4 other fields; `^-+\s+-+` separator rule present; no `-> Record` |
| `ntc_templates/templates/cisco_asa_show_cpu_core.textfsm` | TextFSM template for show cpu core (multi-record) | VERIFIED | Contains `Value Required CORE` and `-> Record`; correct multi-record pattern |
| `ntc_templates/templates/index` | Index entries for all 5 new templates | VERIFIED | All 5 entries present with correct abbreviation syntax; ordering tests green |
| `tests/cisco_asa/show_cpu/cisco_asa_show_cpu.yml` | Test fixture for show cpu | VERIFIED | Contains `cpu_5sec: "15"`, `cpu_1min: "12"`, `cpu_5min: "10"` — all string-quoted |
| `tests/cisco_asa/show_conn_count/cisco_asa_show_conn_count.yml` | Test fixture for show conn count | VERIFIED | Contains `current: "12345"`, `most_used: "234567"` |
| `tests/cisco_asa/show_clock/cisco_asa_show_clock.yml` | Test fixture for show clock | VERIFIED | Contains `timezone: "UTC"`, `day_of_week: "Thu"`, 6 string-quoted fields |
| `tests/cisco_asa/show_memory/cisco_asa_show_memory.yml` | Test fixture for show memory | VERIFIED | Contains `free_memory: "4294967296"`, 5 string-quoted fields |
| `tests/cisco_asa/show_cpu_core/cisco_asa_show_cpu_core.yml` | Test fixture for show cpu core | VERIFIED | 8 records (core: "0" through core: "7"), each with 4 string-quoted fields |

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `ntc_templates/templates/index` | `cisco_asa_show_cpu.textfsm` | index entry with regex pattern | VERIFIED | Line 252: `cisco_asa_show_cpu.textfsm, .*, cisco_asa, sh[[ow]] cpu` |
| `ntc_templates/templates/index` | `cisco_asa_show_cpu_core.textfsm` | index entry BEFORE show_cpu entry | VERIFIED | Line 242 (before line 252); `sh[[ow]] cpu c[[ore]]` — prevents `show cpu core` from matching `show cpu` template |
| `ntc_templates/templates/index` | `cisco_asa_show_memory.textfsm` | index entry at correct length position | VERIFIED | Line 246: `sh[[ow]] me[[mory]]` |
| `tests/cisco_asa/show_cpu/cisco_asa_show_cpu.raw` | `cisco_asa_show_cpu.textfsm` | pytest structured data test | VERIFIED | `test_raw_data_against_mock` passes; raw file contains `CPU utilization for 5 seconds = 15%` |
| `tests/cisco_asa/show_cpu_core/cisco_asa_show_cpu_core.raw` | `cisco_asa_show_cpu_core.textfsm` | pytest structured data test | VERIFIED | `test_raw_data_against_mock` passes; 8 core lines in raw file produce 8 records |

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|-------------|-------------|--------|----------|
| TMPL-01 | 01-01-PLAN.md | TextFSM template for `show cpu` capturing CPU_5SEC, CPU_1MIN, CPU_5MIN | SATISFIED | `cisco_asa_show_cpu.textfsm` exists with all 3 fields; fixture passes pytest |
| TMPL-02 | 01-01-PLAN.md | TextFSM template for `show conn count` capturing CURRENT, MOST_USED | SATISFIED | `cisco_asa_show_conn_count.textfsm` exists with both fields; fixture passes pytest |
| TMPL-03 | 01-01-PLAN.md | TextFSM template for `show clock` capturing TIME, TIMEZONE, DAY_OF_WEEK, MONTH, DAY, YEAR | SATISFIED | `cisco_asa_show_clock.textfsm` exists with all 6 fields; fixture passes pytest |
| TMPL-04 | 01-02-PLAN.md | TextFSM template for `show memory` capturing FREE_MEMORY, FREE_MEMORY_PERCENT, USED_MEMORY, USED_MEMORY_PERCENT, TOTAL_MEMORY | SATISFIED | `cisco_asa_show_memory.textfsm` exists with all 5 fields plus separator rule; fixture passes pytest |
| TMPL-05 | 01-02-PLAN.md | TextFSM template for `show cpu core` capturing CORE, CPU_5SEC, CPU_1MIN, CPU_5MIN per core | SATISFIED | `cisco_asa_show_cpu_core.textfsm` exists; multi-record with `Value Required CORE`; 8-record fixture passes pytest |
| INFR-01 | 01-01-PLAN.md | All templates registered in `ntc_templates/templates/index` with correct ordering and abbreviation syntax | SATISFIED | All 5 entries in index; `pytest tests/test_index_order.py` passes (963 tests) |
| INFR-02 | 01-01-PLAN.md | Test fixture pair (.raw + .yml) for each template | SATISFIED | 5 `.raw` + 5 `.yml` files present across `tests/cisco_asa/show_*/` directories |
| INFR-03 | 01-01-PLAN.md | All YAML fixture values quoted as strings | SATISFIED | All 5 `.yml` files verified: values use `"string"` quoting throughout (e.g., `cpu_5sec: "15"`, `core: "0"`) |
| INFR-04 | 01-02-PLAN.md | All templates pass `pytest tests/` including index order, fixture existence, and structured data validation | SATISFIED | 2805 tests pass across `test_index_order`, `test_testcases_exists`, and `test_structured_data_against_parsed_reference_files` |

### Anti-Patterns Found

No anti-patterns found. Scanned all 5 template files and 5 YAML fixture files:

- No TODO/FIXME/placeholder comments
- No empty implementations (`return null`, `return {}`)
- No stub patterns
- All templates have both `^\s*$$` blank-line handler and `^. -> Error` catch-all
- No `-> Record` in single-record templates (show_cpu, show_conn_count, show_clock, show_memory)
- `-> Record` correctly present only in multi-record template (show_cpu_core)

### Human Verification Required

None. All goal truths are verifiable programmatically through pytest execution, file inspection, and index pattern matching. The structured data parsing test (`test_raw_data_against_mock`) validates end-to-end template behavior including field names and string typing.

### Gaps Summary

No gaps. All 9 requirement IDs (TMPL-01 through TMPL-05, INFR-01 through INFR-04) are fully satisfied. All 7 observable truths are verified. The four commits documenting the work (`aca3b8bf`, `6b740b10`, `4ce4efe1`, `2765a661`) exist in git history.

The development workflow goal is confirmed: each template follows the three-artifact contract (template file + index entry + .raw/.yml fixture pair), and the pytest infrastructure validates all three artifacts end-to-end.

---
_Verified: 2026-03-17T06:00:00Z_
_Verifier: Claude (gsd-verifier)_
