---
phase: 07-ftd-complex-templates
verified: 2026-03-18T10:15:00Z
status: passed
score: 9/9 must-haves verified
re_verification: false
---

# Phase 7: FTD Complex Templates Verification Report

**Phase Goal:** Users can parse four FTD commands with novel parsing challenges — routing tables, matrix formats, deeply nested hierarchical output
**Verified:** 2026-03-18T10:15:00Z
**Status:** passed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | parse_output for show route returns empty list (0 records) when all routing tables are empty | VERIFIED | `parsed_sample: []` in fixture; Value Required NETWORK prevents spurious records; test passes |
| 2 | parse_output for show cluster info load-monitor returns 6 records (3 units x 2 intervals) with UNIT_ID, INTERVAL, and metric fields | VERIFIED | fixture has 6 `unit_id:` entries; 3 "Last interval" + 3 "Average of last 30 intervals"; test passes |
| 3 | parse_output for show cluster info health returns 8 records in wide format with NAME, STATUS_0, STATUS_1, STATUS_2 columns | VERIFIED | fixture has 8 `name:` entries; STATUS_0/1/2 columns present; test passes |
| 4 | All three Plan-01 templates registered in index at correct filename-length-sorted positions | VERIFIED | route(28), health(42), load-monitor(48) all in correct positions in 20-entry cisco_ftd block |
| 5 | parse_output for show crypto accelerator statistics returns 6 records (3 nodes x 2 accelerators) with NODE, ACCEL_ID, and 40+ counter fields | VERIFIED | fixture has 6 `accel_id:` entries; 57 Values in template; test passes |
| 6 | Accelerator 0 (software) records have empty strings for OFFLOAD_* fields | VERIFIED | fixture alternates `offload_input_pkts: ""` (Accel 0) and `offload_input_pkts: "0"` (Accel 1) for all 3 nodes |
| 7 | Accelerator 1 (hardware) records have populated OFFLOAD_* fields | VERIFIED | OFFLOAD_* values are "0" (populated, not empty) for all 3 hardware accelerator records |
| 8 | Capability and Global fields are Filldown across both accelerator records per node | VERIFIED | 14 Filldown Values declared (CAP_* and GLOBAL_*); same values within each node pair confirmed |
| 9 | Template registered in index at correct filename-length position | VERIFIED | crypto_accelerator_statistics at 52 chars, position 2 after packet-distribution(55), before load-monitor(48) |

**Score:** 9/9 truths verified

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `ntc_templates/templates/cisco_ftd_show_route.textfsm` | Cluster-aware routing table parser with Value Required NETWORK | VERIFIED | 20-line template; Filldown NODE, Required NETWORK, 7 route fields; substantive |
| `ntc_templates/templates/cisco_ftd_show_cluster_info_load-monitor.textfsm` | Interval-aware unit metric parser with Filldown INTERVAL | VERIFIED | 24-line template; 3-state FSM (Start, UnitMapping, MetricData); Filldown INTERVAL confirmed |
| `ntc_templates/templates/cisco_ftd_show_cluster_info_health.textfsm` | Wide-format health matrix parser with STATUS_0, STATUS_1, STATUS_2 | VERIFIED | 29-line template; 4-state FSM; STATUS_0/1/2 and MONITOR fields; Unit/Cluster overall handling |
| `ntc_templates/templates/cisco_ftd_show_crypto_accelerator_statistics.textfsm` | Per-accelerator multi-state parser with 45+ Values | VERIFIED | 187-line template; 57 Values; 15 FSM states; OffloadInput/OffloadOutput path branching |
| `tests/cisco_ftd/show_route/cisco_ftd_show_route.raw` | Raw cluster exec show route output | VERIFIED | Contains "fp3140-1(LOCAL):***..." cluster headers; 3 empty routing tables |
| `tests/cisco_ftd/show_route/cisco_ftd_show_route.yml` | Empty parsed_sample | VERIFIED | `parsed_sample: []` exactly as expected |
| `tests/cisco_ftd/show_cluster_info_load-monitor/cisco_ftd_show_cluster_info_load-monitor.raw` | Raw show cluster info load-monitor output | VERIFIED | File exists and passes test |
| `tests/cisco_ftd/show_cluster_info_load-monitor/cisco_ftd_show_cluster_info_load-monitor.yml` | 6-record fixture with interval fields | VERIFIED | 6 unit_id entries; 3 per interval label |
| `tests/cisco_ftd/show_cluster_info_health/cisco_ftd_show_cluster_info_health.raw` | Raw show cluster info health output | VERIFIED | File exists and passes test |
| `tests/cisco_ftd/show_cluster_info_health/cisco_ftd_show_cluster_info_health.yml` | 8-record wide-format fixture | VERIFIED | 8 name entries; interfaces, services, unit/cluster overall |
| `tests/cisco_ftd/show_crypto_accelerator_statistics/cisco_ftd_show_crypto_accelerator_statistics.raw` | Raw 412-line cluster exec output | VERIFIED | Contains "fp3140-1(LOCAL):***..." cluster header |
| `tests/cisco_ftd/show_crypto_accelerator_statistics/cisco_ftd_show_crypto_accelerator_statistics.yml` | 6-record fixture with all 57 fields | VERIFIED | 6 accel_id entries; OFFLOAD_* correctly empty/populated per accelerator type |

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `ntc_templates/templates/index` | `cisco_ftd_show_route.textfsm` | `(?:cl[[uster]]\s+e[[xec]]\s+)?sh[[ow]] ro[[ute]]` | WIRED | Entry confirmed at length 28; optional cluster exec prefix present |
| `ntc_templates/templates/index` | `cisco_ftd_show_cluster_info_load-monitor.textfsm` | `sh[[ow]] cl[[uster]] i[[nfo]] l[[oad-monitor]]` | WIRED | Entry confirmed at length 48 |
| `ntc_templates/templates/index` | `cisco_ftd_show_cluster_info_health.textfsm` | `sh[[ow]] cl[[uster]] i[[nfo]] h[[ealth]]` | WIRED | Entry confirmed at length 42 |
| `ntc_templates/templates/index` | `cisco_ftd_show_crypto_accelerator_statistics.textfsm` | `(?:cl[[uster]]\s+e[[xec]]\s+)?sh[[ow]] cry[[pto]] ac[[celerator]] s[[tatistics]]` | WIRED | Entry confirmed at length 52; optional cluster exec prefix present |

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|-------------|-------------|--------|----------|
| FTD-16 | 07-01-PLAN.md | TextFSM template for `show route` with NODE + routing table fields | SATISFIED | `cisco_ftd_show_route.textfsm` present; Filldown NODE, Required NETWORK; 0 records from empty tables; test passes |
| FTD-17 | 07-01-PLAN.md | TextFSM template for `show cluster info load-monitor` with unit mapping + interval tables | SATISFIED | `cisco_ftd_show_cluster_info_load-monitor.textfsm`; Filldown INTERVAL; 6-record fixture; test passes |
| FTD-18 | 07-01-PLAN.md | TextFSM template for `show cluster info health` with member mapping, interface/service health matrices | SATISFIED | `cisco_ftd_show_cluster_info_health.textfsm`; wide-format STATUS_0/1/2; 8-record fixture; test passes |
| FTD-19 | 07-02-PLAN.md | TextFSM template for `show crypto accelerator statistics` with NODE + capability/global/per-accelerator fields | SATISFIED | `cisco_ftd_show_crypto_accelerator_statistics.textfsm`; 57 Values, 15 states; 6-record fixture; test passes |

**Orphaned requirements check:** REQUIREMENTS.md maps FTD-16, FTD-17, FTD-18, FTD-19 to Phase 7. All four are claimed in plan frontmatter. No orphaned requirements.

### Anti-Patterns Found

None. All four templates are clean with no TODO/FIXME/placeholder comments or empty implementations.

### Human Verification Required

None. All behavioral requirements are verifiable programmatically via TextFSM parsing and pytest. The templates parse correctly and fixtures match actual template output as confirmed by the full test suite.

### Gaps Summary

No gaps. All phase must-haves verified:

- Four TextFSM templates created and substantive (not stubs): route (20 lines), load-monitor (24 lines), health (29 lines), crypto accelerator (187 lines)
- All four templates have the required distinguishing patterns: Required NETWORK, Filldown INTERVAL, STATUS_0/1/2, Required ACCEL_ID
- Eight test fixture pairs (.raw + .yml) exist with correct record counts (0, 6, 8, 6)
- All four index entries present at correct filename-length-sorted positions in the 20-entry cisco_ftd block
- Full test suite passes: 4839 tests green
- All four task commits verified in git history: 667f53b8, d3757033, 7d6744b7, 815acc0a
- Requirements FTD-16, FTD-17, FTD-18, FTD-19 all satisfied

---
_Verified: 2026-03-18T10:15:00Z_
_Verifier: Claude (gsd-verifier)_
