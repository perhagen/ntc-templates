# Project Research Summary

**Project:** ASA/FTD TextFSM Templates (Private Fork of ntc-templates)
**Domain:** TextFSM template authoring for Cisco ASA CLI health monitoring commands
**Researched:** 2026-03-17
**Confidence:** HIGH

## Executive Summary

This project adds 12 new or replacement TextFSM templates to a private fork of ntc-templates, targeted at Cisco ASA 9.8(4) health monitoring commands used by the get-asa-stats automation tool. The ntc-templates project uses a rigid three-artifact contract (template file + index entry + test fixture pair) that is enforced by CI tests. Every template must conform to this contract precisely — there is no flexibility in naming conventions, YAML fixture format, or index file ordering. The recommended approach is to build templates in difficulty order: start with simple single-block commands (`show cpu`, `show conn count`, `show clock`, `show memory`) to establish the development workflow, then tackle template replacements for existing upstream templates (`show version`, `show resource usage`, `show asp drop`, `show interface`), and finally handle the novel pipe-filtered command variants using a synthetic command naming approach.

The key architectural decision is how to handle pipe-filtered commands (`show traffic | i drop`, `show resource usage detail | i Resource|memory`, `show traffic | i 1 minute|Data|side`). The ntc-templates framework has zero precedent for pipe-filtered commands. The recommended approach is to register these under synthetic "clean" command names (e.g., `show traffic drop`, `show traffic summary`) and have the get-asa-stats caller invoke `parse_output()` with the synthetic name rather than the actual pipe-filtered command. This avoids modifying test infrastructure while satisfying the framework conventions.

The biggest risk areas are the index ordering requirement (a subtle non-alphabetical sort that consistently breaks CI), the YAML string-quoting convention (type mismatches cause cryptic test failures), and the `show asp drop` design decision (row-based is strongly recommended over the upstream's brittle 117-Value column-based approach). These risks are well-understood and preventable if established correctly in Phase 1.

## Key Findings

### Recommended Stack

The stack is fully inherited from the ntc-templates project: TextFSM >= 1.1.0, Python 3.10+, Poetry 1.8.2+, pytest, and yamllint. No technology selection is required. The relevant authoring tools are `python -m textfsm <template> <raw_file>` for interactive development and `pytest tests/test_structured_data_against_parsed_reference_files.py -k <command>` for fixture validation. All captured values must be strings — TextFSM does not support numeric types and the consumer (get-asa-stats) handles type conversion.

**Core technologies:**
- TextFSM >= 1.1.0: template parsing engine — project requirement, ntc-templates core dependency
- Python 3.10+: test execution and parse library — project requirement
- pytest: test runner for template validation — parametrized discovery over `.raw`/`.yml` pairs
- yamllint: YAML fixture validation — CI standard

**Key TextFSM features for ASA output:**
- `Value Required`: ensures records with missing key fields are not emitted (use on the primary identifier field)
- `Value List`: collects repeated matches into an array (needed for `show version` interfaces/serials)
- `-> Continue.Record`: captures the new record header AND emits the previous record from the same line (critical for `show interface`)
- `-> Error` catch-all: the ntc-templates strictness convention; every line must match a rule

### Expected Features

This project implements templates for 12 commands. All values are captured as strings per ntc-templates convention. See `.planning/research/FEATURES.md` for complete field lists per command.

**Must have (table stakes — all 12 templates are required):**
- `show cpu` — 3 fields (CPU_5SEC, CPU_1MIN, CPU_5MIN); simplest template, validates workflow
- `show conn count` — 2 fields (CURRENT, MOST_USED); trivially simple
- `show clock` — 6 fields for timestamp components; simple single-block
- `show memory` — 5 fields (FREE_MEMORY, FREE_MEMORY_PERCENT, USED_MEMORY, USED_MEMORY_PERCENT, TOTAL_MEMORY)
- `show cpu core` — 4 fields per core (CORE, CPU_5SEC, CPU_1MIN, CPU_5MIN); multi-record variant
- `show traffic | i drop` (synthetic: `show traffic drop`) — 2 fields (DROP_RATE, TOTAL_DROPPED)
- `show resource usage` — 6 fields per row; upstream template likely reusable as-is
- `show resource usage detail | i Resource|memory` (synthetic: `show resource usage detail memory`) — same fields as resource usage
- `show version` — 5 table-stakes fields + 8 nice-to-have; upstream replacement
- `show traffic | i 1 minute|Data|side` (synthetic: `show traffic summary`) — 4 fields per interface+direction; requires Filldown for interface name
- `show interface` — 20 table-stakes fields (rate fields are the primary value); upstream replacement
- `show asp drop` — row-based: SECTION, REASON_DESCRIPTION, REASON_CODE, COUNT per drop reason; upstream replacement

**Should have (differentiators for template quality):**
- Row-based `show asp drop` design instead of upstream's column-based — future-proof against new ASA versions
- Hardware-level packet/byte counters in `show interface` beyond what upstream captures
- Separate per-core utilization via `show cpu core` (upstream has no equivalent)

**Defer (v2+):**
- Numeric type parsing within TextFSM — explicitly an anti-feature; let the consumer handle types
- Unit strings in captured values ("Mbps", "bytes") — capture numbers only
- Combined templates for pipe-filtered and unfiltered variants of the same command

### Architecture Approach

The ntc-templates three-artifact contract governs everything: every template requires a `.textfsm` file in `ntc_templates/templates/`, an index entry in `ntc_templates/templates/index`, and a test fixture pair (`.raw` + `.yml`) in `tests/cisco_asa/{command}/`. Missing any artifact causes a specific CI test failure. The index uses `[[]]` abbreviation syntax to support command shorthand (`sh[[ow]] ver[[sion]]` matches `sh ver` through `show version`). Index entries within a platform group must be ordered by template filename length (longest first), not alphabetically — this is the most common source of CI failures.

**Major components:**
1. Template file (`ntc_templates/templates/cisco_asa_show_{command}.textfsm`) — TextFSM state machine that parses CLI output into structured records
2. Index entry (`ntc_templates/templates/index`) — CSV entry mapping platform+command regex to template file; governs lookup and abbreviation
3. Test fixture pair (`tests/cisco_asa/{command}/*.raw` + `*.yml`) — raw CLI output and expected parsed output; must agree exactly

**Four structural patterns apply across the 12 templates:**
- Pattern 1 (Tabular multi-row): `show resource usage`, `show cpu core`, `show asp drop` — use `-> Record` per row
- Pattern 2 (Single-block): `show version`, `show memory`, `show cpu`, `show conn count`, `show clock` — values accumulate, single implicit record at EOF
- Pattern 3 (Multi-block with Continue): `show interface` — use `-> Continue.Record` on the block-header line
- Pattern 4 (Filldown): `show traffic summary` — INTERFACE must carry forward to the `out` direction line that omits it

**Pipe-filtered command resolution:**
Pipe-filtered commands are registered under synthetic names without pipe characters. The get-asa-stats caller uses these synthetic names when invoking `parse_output()`. This is the only approach that works within the unmodified ntc-templates test framework.

| Actual command | Synthetic name | Template file |
|---------------|----------------|---------------|
| `show resource usage detail \| i Resource\|memory` | `show resource usage detail memory` | `cisco_asa_show_resource_usage_detail_memory.textfsm` |
| `show traffic \| i 1 minute\|Data\|side` | `show traffic summary` | `cisco_asa_show_traffic_summary.textfsm` |
| `show traffic \| i drop` | `show traffic drop` | `cisco_asa_show_traffic_drop.textfsm` |

### Critical Pitfalls

1. **Index ordering is non-alphabetical and CI-enforced** — Entries within a platform group are ordered by template filename length (longest first), not alphabetically. Add wrong and `test_index_order.py` fails with a cryptic error. Mitigation: measure filename character count before inserting; run `pytest tests/test_index_order.py -x` immediately after every index edit.

2. **YAML fixtures require all values as quoted strings** — YAML auto-types unquoted `0` as integer; TextFSM returns `"0"` as string; `test_structured_data_against_parsed_reference_files.py` fails with no type-mismatch message. Mitigation: always quote every value including numbers, empty strings, and booleans in `.yml` files.

3. **Pipe-filtered commands have no ntc-templates precedent** — The `|` character cannot be encoded in directory names the test framework derives commands from. Mitigation: use synthetic command names (see architecture section); validate by calling `parse_output()` directly before building test fixtures.

4. **Replacing upstream templates breaks existing test fixtures** — The upstream `show_interface` has 10 raw test cases covering port-channels, tunnels, VLANs. A replacement template tuned for ASA 9.8(4) may fail these. Mitigation: catalog all existing `.raw` files before replacement; decide explicitly whether to maintain backward compatibility or archive old fixtures.

5. **`show asp drop` row-based vs. column-based design** — The upstream uses 117 hardcoded Value declarations (one per drop reason); any new drop reason causes a parse error. Mitigation: use row-based design (`Value REASON`, `Value REASON_CODE`, `Value COUNT`, `-> Record` per line). The mock data confirms only a handful of drop reasons are active — row-based output is cleaner and future-proof.

## Implications for Roadmap

Based on research, the recommended phase structure follows the dependency and complexity order identified in all four research files.

### Phase 1: Foundation — Simple New Templates
**Rationale:** These templates require no existing-template replacement, have the simplest output formats, and establish the full three-artifact workflow (template + index entry + test fixture). Completing these first validates the development loop before tackling harder work. Index ordering and YAML quoting pitfalls are best identified and fixed here.
**Delivers:** 5 fully tested templates; validated dev/test workflow; confirmed index ordering pattern for all subsequent phases.
**Addresses:** `show cpu`, `show conn count`, `show clock`, `show memory`, `show cpu core`
**Avoids:** Pitfall 1 (index ordering) — establish the pattern here; Pitfall 4 (YAML quoting) — validate once, reuse pattern everywhere.
**Research flag:** None — standard TextFSM patterns, well-understood from codebase analysis.

### Phase 2: Upstream Template Replacements
**Rationale:** These templates already have index entries and test fixtures. Replacing them requires overwriting the template file AND replacing test fixtures. The `show resource usage` replacement is simplest (tabular format works well with existing template); `show version` is moderate complexity; `show asp drop` needs the row-based design decision; `show interface` is most complex (10 existing raw fixtures, multi-section output, Continue/Record boundary handling).
**Delivers:** 4 improved replacement templates targeted at ASA 9.8(4) output; `show asp drop` converted to row-based design.
**Addresses:** `show version`, `show resource usage`, `show asp drop`, `show interface`
**Avoids:** Pitfall 5 (breaking existing fixtures) — catalog all `.raw` files before replacement; Pitfall 3 (asp drop version dependency) — implement row-based design; Pitfall 7 (Continue misuse) — test `show interface` with 2+ interfaces in fixtures.
**Research flag:** Phase likely needs validation testing against existing raw fixtures before committing. No additional domain research needed — patterns are clear.

### Phase 3: Pipe-Filtered Command Variants
**Rationale:** These are the most novel templates, requiring the synthetic command naming approach. They depend on the naming convention decision being made and validated (recommended in Phase 1 or before Phase 3 begins). The `show resource usage detail memory` template should share field structure with the Phase 2 `show resource usage` template.
**Delivers:** 3 new templates for pipe-filtered commands; end-to-end validation that get-asa-stats can call `parse_output()` with synthetic command names.
**Addresses:** `show resource usage detail | i Resource|memory`, `show traffic | i 1 minute|Data|side` (requires Filldown), `show traffic | i drop`
**Avoids:** Pitfall 2 (pipe-filtered command naming) — synthetic names resolve this completely; Pitfall 6 (Record misuse) — `show traffic drop` is single-record, no Record action needed.
**Research flag:** Validate the synthetic command name approach with a `parse_output()` call before building all three templates. The Filldown pattern for `show traffic summary` should be tested carefully — this is the most unusual parsing pattern in the project.

### Phase Ordering Rationale

- Phase 1 before Phase 2: Simple templates establish conventions (YAML quoting, index ordering, three-artifact workflow) without the risk of breaking existing fixtures. A mistake in Phase 1 affects only new templates; a mistake in Phase 2 can corrupt upstream test coverage.
- Phase 2 before Phase 3: Pipe-filtered commands may reference field naming from `show resource usage`. Having Phase 2 complete provides a validated field naming model.
- `show interface` is last within Phase 2: most complex template (multi-section output, many fields, 10 existing fixtures, Continue/Record semantics). All other work should be complete and CI passing before tackling it.
- `show traffic summary` (Filldown) is last within Phase 3: the Filldown+multi-record pattern is the most unusual; completing simpler Phase 3 templates first validates the synthetic naming approach.

### Research Flags

Phases with well-documented patterns (skip additional research):
- **Phase 1 (simple new templates):** All patterns fully documented from codebase analysis. HIGH confidence. No research needed.
- **Phase 2 except show_interface:** Tabular and single-block patterns are standard. Replacement procedure is clear.

Phases that may need targeted investigation during planning:
- **Phase 2, show_interface replacement:** 10 existing raw fixtures covering multiple interface types. Recommend reviewing all 10 before writing the replacement template to understand which interface type variations must be handled. Not external research — internal codebase review.
- **Phase 3, pipe-filtered naming validation:** Before building all three pipe-filtered templates, do one end-to-end test: create template + index entry + fixture using the synthetic name convention, then call `parse_output()` with the synthetic name from Python. Confirms the approach works before committing to 3 templates.

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | Fully defined by existing project; no technology selection decisions required |
| Features | HIGH | Derived directly from `mock_device_responses.yaml` (actual ASA 9.8(4) output) and existing upstream templates |
| Architecture | HIGH | All findings from direct codebase inspection of test framework, index file, and existing templates; no external sources |
| Pitfalls | HIGH | All pitfalls identified from direct codebase analysis (test source code, index ordering rules, YAML comparison logic) |

**Overall confidence:** HIGH

### Gaps to Address

- **Synthetic command name validation:** The pipe-filtered command naming approach (Option A: synthetic names) is architecturally sound based on how CliTable performs regex matching, but has not been tested end-to-end. Validate with one template before building all three. Risk is LOW — the approach is straightforward.

- **`show interface` upstream fixture compatibility:** The project must decide whether the replacement `show interface` template should be backward-compatible with all 10 existing upstream raw test cases (covering port-channels, tunnels, VLANs, various interface types) or whether to archive non-ASA-9.8(4) fixtures. This is a scoping decision, not a research gap. Recommend: attempt backward compatibility; archive fixtures only if template complexity becomes prohibitive.

- **`show resource usage detail memory` template reuse:** The research suggests this filtered output may be parseable by the existing `show resource usage` template (same tabular format, fewer rows). If reuse is possible via index entry aliasing, Phase 3 work for this template is minimal. Verify before implementation.

- **Index abbreviation convention for new commands:** The correct abbreviation breakpoints for new commands (`sh[[ow]] cl[[ock]]`, `sh[[ow]] co[[nn]] c[[ount]]`, etc.) must match what the ASA CLI actually accepts as abbreviations. These are not validated in the research — use existing ASA entries as the pattern and cross-check against ASA documentation or the mock device if abbreviation testing is needed.

## Sources

### Primary (HIGH confidence)
- `mock_device_responses.yaml` from get-asa-stats project — actual ASA 9.8(4) command output (all 12 commands)
- `ntc_templates/templates/index` — direct inspection of index format, ordering rules, existing ASA entries
- `tests/test_structured_data_against_parsed_reference_files.py` — direct inspection of command derivation logic and comparison assertions
- `tests/test_index_order.py` — direct inspection of index ordering enforcement (length-first sort)
- `tests/test_testcases_exists.py` — direct inspection of fixture requirement enforcement
- Existing cisco_asa templates (`show_asp_drop`, `show_version`, `show_interface`, `show_resource_usage`) — pattern extraction

### Secondary (MEDIUM confidence)
- TextFSM documentation (training data) — syntax features verified against existing working templates in the codebase
- ntc-templates README and project conventions — test workflow and Poetry setup

---
*Research completed: 2026-03-17*
*Ready for roadmap: yes*
