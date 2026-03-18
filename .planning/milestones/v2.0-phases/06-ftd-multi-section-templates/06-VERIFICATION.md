---
phase: 06-ftd-multi-section-templates
verified: 2026-03-18T10:00:00Z
status: passed
score: 9/9 must-haves verified
re_verification: false
---

# Phase 6: FTD Multi-Section Templates Verification Report

**Phase Goal:** Users can parse four FTD commands with multiple distinct sections per node or pipe-filtered output
**Verified:** 2026-03-18T10:00:00Z
**Status:** PASSED
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| #  | Truth                                                                                     | Status     | Evidence                                                                                  |
|----|-------------------------------------------------------------------------------------------|------------|-------------------------------------------------------------------------------------------|
| 1  | show snort statistics parses 3 records (one per node) with NODE + 17 counter fields       | VERIFIED   | Fixture confirms 3 records x 18 fields each; pytest passes                                |
| 2  | show asp inspect-dp snort parses 96 data records (32 instances x 3 nodes), skipping Summary rows | VERIFIED | Fixture has 96 records x 9 fields; 0 records missing 'id'; pytest passes             |
| 3  | show interface parses 3 records (one per node) with NODE + INTERFACE + 25 fields          | VERIFIED   | Fixture confirms 3 records x 27 fields each; pytest passes                                |
| 4  | show traffic drop parses 12 records of paired 1min/5min drop rates                        | VERIFIED   | Fixture has 12 records x 2 fields; first record `{drop_rate_1min: "1", drop_rate_5min: "0"}` |
| 5  | Port-channel 10 and 20 share the same show_interface template                             | VERIFIED   | Index regex `(?:cl[[uster]]\s+e[[xec]]\s+)?sh[[ow]] int[[erface]]` matches any interface |
| 6  | Both Plan 01 templates registered in index with correct sort ordering                     | VERIFIED   | Lines 265 and 268; asp_inspect-dp_snort (43 chars) before snort_statistics (39 chars)     |
| 7  | Both Plan 02 templates registered in index with correct sort ordering                     | VERIFIED   | Lines 270 and 271; traffic_drop (35 chars) before show_interface (32 chars)               |
| 8  | Full test suite passes with all 16 cisco_ftd templates                                    | VERIFIED   | 4823 passed, 0 failures (excluding pre-existing env errors in dev/task scripts)            |
| 9  | Index ordering is valid (test_index_order.py passes)                                      | VERIFIED   | test_index_order.py: 1 passed                                                             |

**Score:** 9/9 truths verified

### Required Artifacts

| Artifact                                                                      | Expected                                                      | Status   | Details                                                   |
|-------------------------------------------------------------------------------|---------------------------------------------------------------|----------|-----------------------------------------------------------|
| `ntc_templates/templates/cisco_ftd_show_snort_statistics.textfsm`             | Filldown NODE + 17 named counter fields, Record on last field | VERIFIED | 18 Value declarations; "Value Filldown NODE"; "Value Required PACKET_DECODE_LEGACY"; `-> Record` on Packet decode legacy line |
| `ntc_templates/templates/cisco_ftd_show_asp_inspect-dp_snort.textfsm`        | Required ID to filter Summary rows, CPU parenthetical regex   | VERIFIED | 9 Value declarations; "Value Required ID (\d+)"; CPU regex `${CPU_TOTAL}%\s+\(\s*${CPU_USR}%\|\s*${CPU_SYS}%\)` |
| `ntc_templates/templates/cisco_ftd_show_interface.textfsm`                    | Filldown NODE + 26 additional fields, Record on 5min drop     | VERIFIED | 27 Value declarations; "Value Filldown NODE"; "Value Required INTERFACE"; `-> Record` on 5min drop rate; `\s+` throughout |
| `ntc_templates/templates/cisco_ftd_show_traffic_drop.textfsm`                | 2 fields, paired-line Record, no NODE or cluster headers      | VERIFIED | 2 Value declarations; "Value Required DROP_RATE_5MIN"; no cluster header rule; `-> Record` on 5min line |
| `tests/cisco_ftd/show_snort_statistics/cisco_ftd_show_snort_statistics.yml`  | 3 records with all 18 fields                                  | VERIFIED | 3 records; 18 fields each; `parsed_sample:` key present   |
| `tests/cisco_ftd/show_asp_inspect-dp_snort/cisco_ftd_show_asp_inspect-dp_snort.yml` | 96 records with 9 fields, no Summary rows             | VERIFIED | 96 records; 9 fields each; first record node=fp3140-1 id=0 pid=62413 cpu_total=58; last record node=fp3140-3 id=31 |
| `tests/cisco_ftd/show_interface/cisco_ftd_show_interface.yml`                | 3 records with 27 fields                                      | VERIFIED | 3 records; 27 fields each; `parsed_sample:` key present   |
| `tests/cisco_ftd/show_traffic_drop/cisco_ftd_show_traffic_drop.yml`          | 12 records with 2 fields                                      | VERIFIED | 12 records; 2 fields each; first record `{drop_rate_1min: "1", drop_rate_5min: "0"}` |

### Key Link Verification

| From                              | To                                             | Via                                                          | Status   | Details                                                                        |
|-----------------------------------|------------------------------------------------|--------------------------------------------------------------|----------|--------------------------------------------------------------------------------|
| `ntc_templates/templates/index`   | `cisco_ftd_show_snort_statistics.textfsm`      | Line 268; after cluster_cpu_usage (40 chars), before cluster_memory (37 chars) | WIRED | Length 39; correctly positioned between 40-char and 37-char entries           |
| `ntc_templates/templates/index`   | `cisco_ftd_show_asp_inspect-dp_snort.textfsm`  | Line 265; after cluster_resource_usage (45 chars), before cluster_conn_count (41 chars) | WIRED | Length 43; correctly positioned between 45-char and 41-char entries  |
| `ntc_templates/templates/index`   | `cisco_ftd_show_traffic_drop.textfsm`          | Line 270; after cluster_memory (37 chars), before show_interface (32 chars)   | WIRED | Length 35; NO cluster exec prefix (pipe-filtered); correctly positioned       |
| `ntc_templates/templates/index`   | `cisco_ftd_show_interface.textfsm`             | Line 271; after traffic_drop (35 chars), before asp_drop (31 chars)           | WIRED | Length 32; optional cluster exec prefix present; correctly positioned         |

### Requirements Coverage

| Requirement | Source Plan | Description                                                                          | Status    | Evidence                                                                                  |
|-------------|-------------|--------------------------------------------------------------------------------------|-----------|-------------------------------------------------------------------------------------------|
| FTD-12      | 06-01       | TextFSM template for `show snort statistics` with NODE + packet/flow/misc counter fields (3 sections per node) | SATISFIED | Template exists with 17 counter fields across 3 section types; 3-record fixture validates |
| FTD-13      | 06-01       | TextFSM template for `show asp inspect-dp snort` with NODE, ID, PID, CPU fields, CONNS, SEGS_PKTS, STATUS | SATISFIED | Template has all 9 required fields; 96-record fixture with no Summary rows validates     |
| FTD-14      | 06-02       | TextFSM template for `show interface` with NODE + 20+ fields (port-channel 10 and 20 share this template) | SATISFIED | Template has 27 fields; index entry matches both port-channel variants                   |
| FTD-15      | 06-02       | TextFSM template for `show traffic drop` (synthetic name for `show traffic \| include drop`) | SATISFIED | Template has 2 drop rate fields; no cluster headers; 12-record fixture validates         |

### Anti-Patterns Found

No significant anti-patterns detected in any of the 4 templates or 8 fixture files. All templates have substantive implementations with full Value declarations, specific regex rules per field, and `-> Record` triggers. No TODOs, placeholders, stub handlers, or empty returns found.

Note: `test_development_scripts.py` and `test_tasks.py` have pre-existing import collection errors (unrelated to Phase 6 — missing external dependencies in the workspace environment). The 4823 core tests all pass when these two files are excluded.

### Human Verification Required

None — all acceptance criteria are programmatically verifiable for this phase. Template parsing behavior is fully validated by the pytest fixture comparison tests.

### Gaps Summary

No gaps. All 9 observable truths are verified, all 8 artifacts pass the three-level check (exists, substantive, wired), all 4 key links are confirmed in the index at correct sort positions, and all 4 requirements (FTD-12 through FTD-15) are satisfied with evidence.

The phase goal is fully achieved: users can parse all four FTD commands —
- `show snort statistics` (3 nodes x 18 fields, flattened multi-section counters)
- `show asp inspect-dp snort` (96 records x 9 fields, Summary rows filtered via Required ID)
- `show interface` (3 nodes x 27 fields, Filldown NODE, optional cluster exec prefix)
- `show traffic | include drop` (12 paired drop rate records, no cluster headers)

All 4823 core tests pass. Index ordering is valid. 16 cisco_ftd templates are registered and functional.

---

_Verified: 2026-03-18T10:00:00Z_
_Verifier: Claude (gsd-verifier)_
