---
phase: 02-upstream-template-replacements
verified: 2026-03-17T00:00:00Z
status: passed
score: 9/9 must-haves verified
re_verification: false
---

# Phase 02: Upstream Template Replacements Verification Report

**Phase Goal:** Users can parse four ASA commands that had inadequate upstream templates, with output tailored to ASA 9.8(4) format
**Verified:** 2026-03-17
**Status:** passed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | parse_output for show resource usage returns RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT per row from ASA 9.8(4) output | VERIFIED | Template has all 6 Values; fixture `cisco_asa_show_resource_usage2.raw` parses 4 rows correctly incl. "MAC Addresses" with leading-whitespace fix |
| 2 | parse_output for show version returns VERSION, UPTIME, HOSTNAME, HARDWARE, IMAGE and extended fields (MEM_SIZE, ASA_EXTRA, FIREWALL_MODE) from ASA 9.8(4) output | VERIFIED | Template has all 21 Values; `cisco_asa_show_version_asa984.yml` confirms version:"9.8(4)", mem_size:"8192", asa_extra, 4 interfaces |
| 3 | All 4 existing show_version upstream fixtures still pass with the replacement template | VERIFIED | 5 show_version tests pass (4 upstream + 1 new ASA 9.8(4)); upstream .yml files updated with mem_size/asa_extra/firewall_mode |
| 4 | The existing show_resource_usage upstream fixture still passes | VERIFIED | Both resource_usage tests pass (original + new) |
| 5 | parse_output for show asp drop returns per-row records with SECTION, REASON_DESCRIPTION, REASON_CODE, COUNT | VERIFIED | Row-based template (14 lines, 4 Values); `cisco_asa_show_asp_drop_asa984.yml` has 6 records with correct section tracking via Filldown |
| 6 | parse_output for show interface returns records with 20+ fields including INPUT_PACKETS, INPUT_BYTES, OUTPUT_PACKETS, OUTPUT_BYTES, INPUT_ERRORS, OUTPUT_ERRORS | VERIFIED | Template has 42 Values (33 original + 9 new); `cisco_asa_show_interface_asa984.yml` confirms all 9 new counter fields |
| 7 | Both existing show_asp_drop .raw files parse correctly with the new row-based template | VERIFIED | All 3 asp_drop tests pass; upstream .yml files regenerated (93 and 54 row-based records) |
| 8 | All 10 existing show_interface upstream fixtures pass with the extended template | VERIFIED | All 11 show_interface tests pass (10 upstream + 1 new ASA 9.8(4)); all 10 upstream .yml files updated with 9 new fields |
| 9 | Full pytest suite passes with no regressions | VERIFIED | 25/25 tests pass across all 4 commands; index ordering test passes; commits verified |

**Score:** 9/9 truths verified

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `ntc_templates/templates/cisco_asa_show_resource_usage.textfsm` | show resource usage template with leading-whitespace fix | VERIFIED | Contains "Value Required RESOURCE"; `^\s*${RESOURCE}` handles leading whitespace |
| `ntc_templates/templates/cisco_asa_show_version.textfsm` | Replacement show version template with extended fields | VERIFIED | Contains "Value VERSION", "Value MEM_SIZE", "Value ASA_EXTRA", "Value FIREWALL_MODE"; 21 Values, 99 lines |
| `ntc_templates/templates/cisco_asa_show_asp_drop.textfsm` | Row-based asp drop template replacing 117-column design | VERIFIED | Contains "Value Filldown SECTION", "Value Required REASON_CODE"; 14 lines replacing 244; does NOT contain "FLOW_DROP_ACL_DROP" |
| `ntc_templates/templates/cisco_asa_show_interface.textfsm` | Extended show interface template with hardware counter fields | VERIFIED | Contains "Value INPUT_PACKETS", "Value OUTPUT_BYTES", "Value CRC", "Value COLLISIONS"; 42 Values total |
| `tests/cisco_asa/show_resource_usage/cisco_asa_show_resource_usage2.raw` | ASA 9.8(4) raw fixture for show resource usage | VERIFIED | File exists; 4 resource rows with leading-space format |
| `tests/cisco_asa/show_resource_usage/cisco_asa_show_resource_usage2.yml` | Expected parse output for ASA 9.8(4) show resource usage | VERIFIED | 4 records: Conns, Hosts, IPsec, MAC Addresses — all values quoted |
| `tests/cisco_asa/show_version/cisco_asa_show_version_asa984.raw` | ASA 9.8(4) raw fixture for show version | VERIFIED | File exists; contains "9.8(4)" header |
| `tests/cisco_asa/show_version/cisco_asa_show_version_asa984.yml` | Expected parse output for ASA 9.8(4) show version | VERIFIED | version:"9.8(4)", hardware:"ASA5525", mem_size:"8192", 4 interfaces |
| `tests/cisco_asa/show_asp_drop/cisco_asa_show_asp_drop_asa984.raw` | ASA 9.8(4) raw fixture for show asp drop | VERIFIED | File exists; contains "acl-drop"; tricky "Flow drop:" in description correctly handled |
| `tests/cisco_asa/show_asp_drop/cisco_asa_show_asp_drop_asa984.yml` | Expected parse output for ASA 9.8(4) show asp drop | VERIFIED | 6 records; section tracking: 4 Frame + 2 Flow |
| `tests/cisco_asa/show_interface/cisco_asa_show_interface_asa984.raw` | ASA 9.8(4) raw fixture for show interface | VERIFIED | File exists; contains "Ethernet2/1" |
| `tests/cisco_asa/show_interface/cisco_asa_show_interface_asa984.yml` | Expected parse output for ASA 9.8(4) show interface | VERIFIED | input_packets:"8388608", input_bytes:"5368709120", all 9 new counter fields present |

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `cisco_asa_show_resource_usage.textfsm` | `tests/cisco_asa/show_resource_usage/` | pytest fixture parsing | WIRED | 2/2 fixtures pass: original + asa984 |
| `cisco_asa_show_version.textfsm` | `tests/cisco_asa/show_version/` | pytest fixture parsing | WIRED | 5/5 fixtures pass: 4 upstream + asa984; upstream .yml files updated |
| `cisco_asa_show_asp_drop.textfsm` | `tests/cisco_asa/show_asp_drop/` | pytest fixture parsing with row-based schema | WIRED | 3/3 fixtures pass: 2 regenerated upstream + asa984 |
| `cisco_asa_show_interface.textfsm` | `tests/cisco_asa/show_interface/` | pytest fixture parsing with extended fields | WIRED | 11/11 fixtures pass: 10 updated upstream + asa984 |
| All 4 templates | `ntc_templates/templates/index` | index registration | WIRED | All 4 commands registered in index; index ordering test passes |

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|------------|-------------|--------|----------|
| TMPL-06 | 02-01-PLAN.md | Replacement TextFSM template for `show version` capturing VERSION, UPTIME, HOSTNAME, HARDWARE, IMAGE (plus extended fields) | SATISFIED | Template has 21 Values including MEM_SIZE, ASA_EXTRA, FIREWALL_MODE; all 5 fixtures pass |
| TMPL-07 | 02-01-PLAN.md | Replacement TextFSM template for `show resource usage` capturing RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT per row | SATISFIED | Template handles leading-whitespace ASA 9.8(4) format; both fixtures pass |
| TMPL-08 | 02-02-PLAN.md | Replacement TextFSM template for `show asp drop` using row-based design with SECTION, REASON_DESCRIPTION, REASON_CODE, COUNT per drop reason | SATISFIED | Row-based template (4 Values, 14 lines); all 3 fixtures pass including Filldown section tracking |
| TMPL-09 | 02-02-PLAN.md | Replacement TextFSM template for `show interface` capturing 20+ fields including traffic stats, rates, and hardware counters | SATISFIED | 42 Values (9 new hardware counters); all 11 fixtures pass backward-compatible |

### Anti-Patterns Found

None detected across all 4 template files. No TODO/FIXME/placeholder comments. No stub implementations.

### Human Verification Required

None. All behavioral claims are fully verifiable via pytest fixture tests.

## Summary

Phase 02 achieves its goal completely. All four upstream template replacements are implemented, wired, tested, and backward-compatible:

- **TMPL-07 (show resource usage):** Template fixed for leading-whitespace ASA 9.8(4) resource names. Both the original upstream fixture and the new ASA 9.8(4) fixture pass.
- **TMPL-06 (show version):** Template extended from 18 to 21 Values adding MEM_SIZE, ASA_EXTRA, and FIREWALL_MODE. Hardware line parsing split into model-only (fallback) and model+RAM+CPU (more specific). All 4 upstream .yml files updated; all 5 fixtures pass.
- **TMPL-08 (show asp drop):** Complete redesign from 117-Value flat schema (244 lines) to 4-Value row-based design (14 lines) using Filldown SECTION. Alternate rule added for truncated reason codes. All 3 fixtures pass with 93 and 54 records respectively for the upstream fixtures.
- **TMPL-09 (show interface):** Extended from 33 to 42 Values with 9 hardware counter fields. All 10 upstream .yml files updated with new fields (empty string for interfaces without hardware counters). All 11 fixtures pass.

Four commits verified (bb00b9cc, 08ed275b, 735c7163, 339b8859). No regressions. Index ordering test passes.

---

_Verified: 2026-03-17_
_Verifier: Claude (gsd-verifier)_
