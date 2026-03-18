---
phase: 04-ftd-foundation-templates
verified: 2026-03-18T08:30:00Z
status: passed
score: 7/7 must-haves verified
re_verification: false
---

# Phase 4: FTD Foundation Templates Verification Report

**Phase Goal:** Users can parse five basic FTD commands into structured data, establishing cluster-aware parsing patterns (Filldown NODE, bracket headers, summary+per-node blocks) that all subsequent FTD phases build on
**Verified:** 2026-03-18T08:30:00Z
**Status:** passed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | parse_output(platform='cisco_ftd', command='show time') returns 1 record with UTC and LOCALTIME fields | VERIFIED | show_time.yml: 1 record with `utc` and `localtime`; test_raw_data_against_mock PASSED |
| 2 | parse_output(platform='cisco_ftd', command='show version') returns 1 record with NODE, MODEL, UUID, LSP_VERSION, VDB_VERSION | VERIFIED | show_version.yml: 1 record with all 5 fields; test_raw_data_against_mock PASSED |
| 3 | parse_output(platform='cisco_ftd', command='show crypto accelerator usage') returns 3 records with NODE and crypto utilization fields | VERIFIED | show_crypto_accelerator_usage.yml: 3 records (fp3140-1/2/3) with NODE, IPSEC_SSL_CORES/UTILIZATION, ASYMMETRIC_CORES/UTILIZATION; PASSED |
| 4 | parse_output(platform='cisco_ftd', command='show cluster cpu usage') returns 4 records: 1 summary (NODE='Cluster') + 3 per-node | VERIFIED | show_cluster_cpu_usage.yml: 4 records with NODE="Cluster" summary + fp3140-1/2/3; test PASSED |
| 5 | parse_output(platform='cisco_ftd', command='show cluster memory') returns 4 records: 1 summary (NODE='Cluster') + 3 per-node | VERIFIED | show_cluster_memory.yml: 4 records with NODE="Cluster" summary + fp3140-1/2/3; test PASSED |
| 6 | All 5 Phase 4 FTD index entries exist in correct length-descending order | VERIFIED | Index lines 260-265: crypto_accelerator_usage, vpn-sessiondb_anyconnect, cluster_cpu_usage, cluster_memory, version, time in descending order; test_index_ordering PASSED |
| 7 | All FTD templates pass full pytest suite with zero failures | VERIFIED | 4783 passed, 0 failures; 26 cisco_ftd-specific tests all PASSED |

**Score:** 7/7 truths verified

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `ntc_templates/templates/cisco_ftd_show_time.textfsm` | show time template with UTC | VERIFIED | Contains `Value UTC (.+)`, `Value LOCALTIME (.+)`, `^. -> Error`; 8 lines, substantive |
| `ntc_templates/templates/cisco_ftd_show_version.textfsm` | show version with bracket header | VERIFIED | Contains `Value Filldown NODE (\S+)`, `Value Required MODEL (.+)`, `^-+\[\s*${NODE}\s*\]-+`; 15 lines |
| `ntc_templates/templates/cisco_ftd_show_crypto_accelerator_usage.textfsm` | crypto usage with standard cluster header | VERIFIED | Contains `Value Filldown NODE (\S+?)`, `Value Required IPSEC_SSL_CORES`, cluster header regex; 12 lines |
| `ntc_templates/templates/cisco_ftd_show_cluster_cpu_usage.textfsm` | cluster CPU with summary+per-node | VERIFIED | Contains `Value Filldown NODE (\S+?)`, `^Usage\s+Summary\s+In\s+${NODE}:\*+`, `^CPU\s+[Uu]tilization...-> Record`; 11 lines |
| `ntc_templates/templates/cisco_ftd_show_cluster_memory.textfsm` | cluster memory with summary+per-node | VERIFIED | Contains `Value Filldown NODE (\S+?)`, `Value Required FREE_MEMORY`, summary and per-node headers, `^Total\s+memory...-> Record`; 17 lines |
| `ntc_templates/templates/index` | 5 Phase 4 entries in length-descending order | VERIFIED | Lines 260-265 contain all 5 entries; index order test PASSED |
| `tests/cisco_ftd/show_time/cisco_ftd_show_time.raw` | Raw show time output | VERIFIED | 2 lines with UTC and Localtime entries |
| `tests/cisco_ftd/show_time/cisco_ftd_show_time.yml` | Expected 1-record output | VERIFIED | 1 record, all values quoted as strings |
| `tests/cisco_ftd/show_version/cisco_ftd_show_version.raw` | Raw show version output | VERIFIED | Fixture exists, test_raw_data_against_mock PASSED |
| `tests/cisco_ftd/show_version/cisco_ftd_show_version.yml` | Expected 1-record output with NODE=fp3140-1 | VERIFIED | NODE="fp3140-1", model/uuid/lsp_version/vdb_version all present |
| `tests/cisco_ftd/show_crypto_accelerator_usage/cisco_ftd_show_crypto_accelerator_usage.raw` | Raw 3-node cluster output | VERIFIED | Fixture exists, test_raw_data_against_mock PASSED |
| `tests/cisco_ftd/show_crypto_accelerator_usage/cisco_ftd_show_crypto_accelerator_usage.yml` | Expected 3-record output | VERIFIED | 3 records: fp3140-1/2/3 with correct crypto fields |
| `tests/cisco_ftd/show_cluster_cpu_usage/cisco_ftd_show_cluster_cpu_usage.raw` | Raw cluster CPU output with summary+per-node | VERIFIED | 4 blocks: Usage Summary In Cluster + fp3140-1(LOCAL) + fp3140-2 + fp3140-3 |
| `tests/cisco_ftd/show_cluster_cpu_usage/cisco_ftd_show_cluster_cpu_usage.yml` | Expected 4-record output | VERIFIED | 4 records: Cluster(cpu_5sec="22"), fp3140-1/2/3 |
| `tests/cisco_ftd/show_cluster_memory/cisco_ftd_show_cluster_memory.raw` | Raw cluster memory output | VERIFIED | Fixture exists, test_raw_data_against_mock PASSED |
| `tests/cisco_ftd/show_cluster_memory/cisco_ftd_show_cluster_memory.yml` | Expected 4-record output | VERIFIED | 4 records: Cluster(total_memory="225639341751") + fp3140-1/2/3 |

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `ntc_templates/templates/index` | `cisco_ftd_show_time.textfsm` | index lookup `cisco_ftd_show_time` | WIRED | Line 265: `cisco_ftd_show_time.textfsm, .*, cisco_ftd, sh[[ow]] ti[[me]]` |
| `tests/cisco_ftd/show_time/cisco_ftd_show_time.yml` | `cisco_ftd_show_time.textfsm` | fixture validation (utc field) | WIRED | `utc:` key present in yml; test_raw_data_against_mock PASSED |
| `cisco_ftd_show_cluster_cpu_usage.textfsm` | Usage Summary In Cluster header | summary header regex capturing NODE='Cluster' | WIRED | `^Usage\s+Summary\s+In\s+${NODE}:\*+` at line 7; raw fixture confirms header text `Usage Summary In Cluster:***` |
| `cisco_ftd_show_cluster_memory.textfsm` | standard cluster header | Filldown NODE propagation | WIRED | `^\s*${NODE}(?:\(LOCAL\))?:\*{5,}` at line 10; fixture shows `fp3140-1(LOCAL):****` and `fp3140-2/3:****` |

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|------------|-------------|--------|----------|
| FTD-01 | 04-01 | show time template: UTC, LOCALTIME | SATISFIED | cisco_ftd_show_time.textfsm verified; 1-record fixture passes |
| FTD-02 | 04-01 | show version template: NODE, MODEL, UUID, LSP_VERSION, VDB_VERSION (bracket header) | SATISFIED | cisco_ftd_show_version.textfsm with `^-+\[\s*${NODE}\s*\]-+`; 1-record fixture passes |
| FTD-03 | 04-02 | show cluster cpu usage: NODE, CPU_5SEC, CPU_1MIN, CPU_5MIN (summary+per-node) | SATISFIED | cisco_ftd_show_cluster_cpu_usage.textfsm; 4-record fixture (Cluster+fp3140-1/2/3) passes |
| FTD-04 | 04-02 | show cluster memory: NODE, FREE_MEMORY, FREE_PERCENT, USED_MEMORY, USED_PERCENT, TOTAL_MEMORY | SATISFIED | cisco_ftd_show_cluster_memory.textfsm; 4-record fixture passes |
| FTD-05 | 04-01 | show crypto accelerator usage: NODE, IPSEC_SSL_CORES, IPSEC_SSL_UTILIZATION, ASYMMETRIC_CORES, ASYMMETRIC_UTILIZATION | SATISFIED | cisco_ftd_show_crypto_accelerator_usage.textfsm; 3-record fixture passes |
| FTD-INFR-01 | 04-01 | All 19 FTD templates registered in index with correct ordering | SATISFIED (partial) | Phase 4 adds 5 entries; index order test PASSED. 14 remaining entries in later phases |
| FTD-INFR-02 | 04-01, 04-02 | Test fixture pair (.raw + .yml) for each template | SATISFIED | All 5 new templates have .raw + .yml fixture pairs |
| FTD-INFR-03 | 04-01, 04-02 | All YAML fixture values quoted as strings | SATISFIED | All 5 yml files verified — every value in double quotes |
| FTD-INFR-04 | 04-01, 04-02 | All FTD templates pass pytest | SATISFIED | 4783 tests passed, 0 failures; 26 cisco_ftd tests all PASSED |
| FTD-INFR-05 | 04-01, 04-02 | Cluster-aware templates include NODE field | SATISFIED | All 4 cluster templates (show_version, crypto, cpu, memory) have `Value Filldown NODE` |

### Anti-Patterns Found

No anti-patterns detected across all 5 template files.

| File | Line | Pattern | Severity | Impact |
|------|------|---------|----------|--------|
| — | — | None | — | — |

Notable pattern decisions documented in SUMMARY.md and applied correctly:
- `-> Continue` removed from all header rules (would trigger `^. -> Error` catch-all)
- Non-greedy `\S+?` used in cluster templates to strip `(LOCAL)` suffix from NODE capture
- No `-> Continue` on any header rule across all 5 templates — consistent pattern

### Human Verification Required

None. All verifications were completed programmatically:
- Template files read and content verified against spec
- Fixture YML values spot-checked against plan expectations
- Test suite executed (4783/4783 passing)
- Index entries and ordering confirmed

### Gaps Summary

No gaps. All 7 must-have truths verified, all 16 artifacts exist and are substantive, all 4 key links are wired, all 10 requirements satisfied, full test suite green.

---

## Commit Verification

All commits referenced in SUMMARY.md are present in git history:
- `62e79e59` — feat(04-01): add show_time, show_version, show_crypto_accelerator_usage templates
- `ec6785a3` — feat(04-01): add test fixtures, index entries, and fix template bugs
- `146d193c` — feat(04-02): add show_cluster_cpu_usage and show_cluster_memory templates
- `f34d3136` — feat(04-02): add test fixtures and index entries for cluster CPU and memory

---

_Verified: 2026-03-18T08:30:00Z_
_Verifier: Claude (gsd-verifier)_
