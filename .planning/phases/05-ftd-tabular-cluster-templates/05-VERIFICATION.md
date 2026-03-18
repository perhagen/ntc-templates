---
phase: 05-ftd-tabular-cluster-templates
verified: 2026-03-18T09:00:00Z
status: passed
score: 7/7 must-haves verified
re_verification: false
---

# Phase 5: FTD Tabular Cluster Templates Verification Report

**Phase Goal:** Users can parse six FTD commands that produce tabular multi-row output per cluster node
**Verified:** 2026-03-18T09:00:00Z
**Status:** PASSED
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | show cpu core returns 84 records (28 cores x 3 nodes) with NODE, CORE, CPU_5SEC, CPU_1MIN, CPU_5MIN | VERIFIED | 84 entries in show_cpu_core.yml; template has `Value Filldown NODE`, `Value Required CORE`, decimal CPU regex `[\d.]+` |
| 2 | show asp drop returns 7 records with NODE, SECTION, NAME, SHORT_NAME, COUNT; empty Flow drop sections produce no records | VERIFIED | 7 entries in show_asp_drop.yml (3+2+2 per node); template uses `Value Required NAME` to suppress empty sections; Filldown SECTION with Continue pattern |
| 3 | show cluster resource usage returns 34 records (16 summary + 18 per-node) with NODE, RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT | VERIFIED | 34 entries in show_cluster_resource_usage.yml; template handles `N/A` and `unlimited` via `\S+` regex; `Usage\s+Summary\s+In\s+${NODE}` pattern sets NODE=Cluster |
| 4 | show cluster info packet-distribution returns 3 records with UNIT, TOTAL_RCVD, FWD, LOCALLY_PROCESSED | VERIFIED | 3 entries in show_cluster_info_packet-distribution.yml; template uses UNIT (not NODE) as cluster-native identifier; no Filldown NODE |
| 5 | show snort tls-offload tracker returns 3 records (one per node) with NODE + 14 counter fields | VERIFIED | 3 entries in show_snort_tls-offload_tracker.yml; template has 14 counter fields; `Value Required CPS_COMPLETED` triggers Record on last field per node section |
| 6 | show cluster conn count returns 4 records (1 summary + 3 per-node) with NODE, IN_USE, MOST_USED and 6 other fields | VERIFIED | 4 entries in show_cluster_conn_count.yml; summary record has empty strings for all most_used fields; two distinct line format patterns handle summary vs per-node |
| 7 | All 6 Phase 5 templates pass the full test suite (4807 tests, 0 failures) | VERIFIED | `pytest tests/ --ignore=tests/test_development_scripts.py --ignore=tests/test_tasks.py` passes 4807/4807; collection errors are pre-existing unrelated failures (missing `invoke` module) |

**Score:** 7/7 truths verified

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `ntc_templates/templates/cisco_ftd_show_cpu_core.textfsm` | Tabular per-node CPU core parsing | VERIFIED | Contains `Value Filldown NODE (\S+?)` and `Value Required CORE (\d+)`; decimal CPU regex `[\d.]+` |
| `ntc_templates/templates/cisco_ftd_show_asp_drop.textfsm` | Row-based ASP drop with Filldown SECTION | VERIFIED | Contains `Value Filldown NODE`, `Value Filldown SECTION`, `Value Required NAME`; Continue pattern on section header |
| `ntc_templates/templates/cisco_ftd_show_cluster_resource_usage.textfsm` | Summary+per-node resource usage | VERIFIED | Contains `Value Filldown NODE`; `Usage\s+Summary\s+In\s+${NODE}:\*+` pattern; PEAK/LIMIT use `\S+` |
| `ntc_templates/templates/cisco_ftd_show_cluster_info_packet-distribution.textfsm` | Simple table without cluster exec prefix | VERIFIED | Contains `Value Required UNIT`; no NODE field; correct hyphenated filename |
| `ntc_templates/templates/cisco_ftd_show_snort_tls-offload_tracker.textfsm` | Key-value per-node flattened to single record | VERIFIED | Contains `Value Filldown NODE` and `Value Required CPS_COMPLETED`; 14 counter fields; handles `\(ms\)` and `\(us\)` unit annotations |
| `ntc_templates/templates/cisco_ftd_show_cluster_conn_count.textfsm` | Summary+per-node with varying field counts | VERIFIED | Contains `Value Filldown NODE`, `most\s+used`, `Usage\s+Summary\s+In\s+${NODE}:\*+`; two Record-triggering patterns |
| `tests/cisco_ftd/show_cpu_core/cisco_ftd_show_cpu_core.{raw,yml}` | 84-record fixture pair | VERIFIED | Both files exist; 84 records in parsed_sample; all values quoted as strings |
| `tests/cisco_ftd/show_asp_drop/cisco_ftd_show_asp_drop.{raw,yml}` | 7-record fixture pair | VERIFIED | Both files exist; 7 records in parsed_sample; all values quoted as strings |
| `tests/cisco_ftd/show_cluster_resource_usage/cisco_ftd_show_cluster_resource_usage.{raw,yml}` | 34-record fixture pair | VERIFIED | Both files exist; 34 records in parsed_sample; N/A and unlimited values properly quoted |
| `tests/cisco_ftd/show_cluster_info_packet-distribution/cisco_ftd_show_cluster_info_packet-distribution.{raw,yml}` | 3-record fixture pair | VERIFIED | Both files exist with hyphenated names; 3 records in parsed_sample |
| `tests/cisco_ftd/show_snort_tls-offload_tracker/cisco_ftd_show_snort_tls-offload_tracker.{raw,yml}` | 3-record fixture pair with 15 fields | VERIFIED | Both files exist with hyphenated names; 3 records in parsed_sample |
| `tests/cisco_ftd/show_cluster_conn_count/cisco_ftd_show_cluster_conn_count.{raw,yml}` | 4-record fixture pair | VERIFIED | Both files exist; 4 records; summary record has empty strings for most_used fields |

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `ntc_templates/templates/index` line 260 | `cisco_ftd_show_cluster_info_packet-distribution.textfsm` | index entry | WIRED | `sh[[ow]] cl[[uster]] i[[nfo]] p[[acket-distribution]]` — no cluster exec prefix, correct |
| `ntc_templates/templates/index` line 261 | `cisco_ftd_show_snort_tls-offload_tracker.textfsm` | index entry | WIRED | `(?:cl[[uster]]\s+e[[xec]]\s+)?sh[[ow]] sn[[ort]] tl[[s-offload]] t[[racker]]` |
| `ntc_templates/templates/index` line 264 | `cisco_ftd_show_cluster_resource_usage.textfsm` | index entry | WIRED | `sh[[ow]] cl[[uster]] r[[esource]] u[[sage]]` |
| `ntc_templates/templates/index` line 265 | `cisco_ftd_show_cluster_conn_count.textfsm` | index entry | WIRED | `sh[[ow]] cl[[uster]] co[[nn]] co[[unt]]` |
| `ntc_templates/templates/index` line 268 | `cisco_ftd_show_asp_drop.textfsm` | index entry | WIRED | `(?:cl[[uster]]\s+e[[xec]]\s+)?sh[[ow]] as[[p]] d[[rop]]` |
| `ntc_templates/templates/index` line 269 | `cisco_ftd_show_cpu_core.textfsm` | index entry | WIRED | `(?:cl[[uster]]\s+e[[xec]]\s+)?sh[[ow]] cp[[u]] co[[re]]` |

All 6 index entries are present in correct length-descending order (47, 40, 39, 39, 37, 33, 32, 29, 23, 23, 22, 19) among 12 total cisco_ftd entries.

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|-------------|-------------|--------|----------|
| FTD-06 | 05-01-PLAN | TextFSM template for `show cpu core` with NODE, CORE, CPU_5SEC, CPU_1MIN, CPU_5MIN (28 cores x 3 nodes) | SATISFIED | Template exists, 84-record fixture passes test suite |
| FTD-07 | 05-01-PLAN | TextFSM template for `show asp drop` with NODE, SECTION, NAME, SHORT_NAME, COUNT (row-based with Filldown) | SATISFIED | Template exists with Filldown SECTION + Continue pattern, 7-record fixture passes |
| FTD-08 | 05-01-PLAN | TextFSM template for `show cluster resource usage` with NODE, RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT | SATISFIED | Template exists, 34-record fixture with N/A/unlimited values passes |
| FTD-09 | 05-02-PLAN | TextFSM template for `show cluster info packet-distribution` with UNIT, TOTAL_RCVD, FWD, LOCALLY_PROCESSED | SATISFIED | Template exists with hyphenated filename, 3-record fixture passes |
| FTD-10 | 05-02-PLAN | TextFSM template for `show snort tls-offload tracker` with NODE + 14 counter fields per node | SATISFIED | Template exists with hyphenated filename, 3-record fixture with 15 fields passes |
| FTD-11 | 05-02-PLAN | TextFSM template for `show cluster conn count` with NODE + connection count fields (summary + per-node) | SATISFIED | Template exists, 4-record fixture with empty most_used in summary passes |

All 6 requirements FTD-06 through FTD-11 are satisfied. No orphaned requirements found.

### Anti-Patterns Found

No anti-patterns found across the 6 templates. All templates contain:
- Substantive parsing rules (no TODOs, no placeholder patterns)
- Proper `^. -> Error` catch-all rules to prevent silent parse failures
- `Value Required` fields to prevent spurious empty records
- `Filldown NODE` pattern on cluster-aware templates

### Human Verification Required

None. All observable truths are verifiable programmatically:
- Record counts confirmed by fixture file inspection
- Template patterns confirmed by file content inspection
- Index wiring confirmed by grep of index file
- Test suite confirms end-to-end parse correctness (4807 tests passing)

### Notable Implementation Detail

Plan 05-02 specified filenames using underscores (`packet_distribution`, `tls_offload`) but the implementation correctly used hyphens (`packet-distribution`, `tls-offload`) to match the hyphenated CLI commands. The test framework derives command names from filenames by converting underscores to spaces while preserving hyphens, so the hyphenated filenames are required for correct command routing. This was an auto-fixed deviation documented in 05-02-SUMMARY.md.

### Gaps Summary

No gaps. All 7 truths verified, all 12 artifacts pass all three levels (exists, substantive, wired), all 6 key links confirmed present and in correct index position, all 6 requirements satisfied, 4807 tests passing.

---

_Verified: 2026-03-18T09:00:00Z_
_Verifier: Claude (gsd-verifier)_
