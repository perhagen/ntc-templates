# Roadmap: ASA/FTD Templates (Private Fork)

## Overview

This project delivers 12 TextFSM templates for Cisco ASA health monitoring commands, progressing from simple new templates (establishing the development workflow) through upstream template replacements (handling backward compatibility) to pipe-filtered command variants (using a synthetic naming approach). Each phase produces fully tested, index-registered templates that parse ASA 9.8(4) CLI output into structured data for get-asa-stats.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [ ] **Phase 1: Simple New Templates** - Five new templates for straightforward ASA commands, establishing the three-artifact workflow and conventions
- [ ] **Phase 2: Upstream Template Replacements** - Four replacement templates for existing upstream templates, tuned to ASA 9.8(4) output
- [ ] **Phase 3: Pipe-Filtered Command Variants** - Three templates for pipe-filtered commands using synthetic command names

## Phase Details

### Phase 1: Simple New Templates
**Goal**: Users can parse five basic ASA health commands into structured data, and the development workflow (template + index + fixture) is validated
**Depends on**: Nothing (first phase)
**Requirements**: TMPL-01, TMPL-02, TMPL-03, TMPL-04, TMPL-05, INFR-01, INFR-02, INFR-03, INFR-04
**Success Criteria** (what must be TRUE):
  1. Running `parse_output(platform="cisco_asa", command="show cpu")` returns a list with CPU_5SEC, CPU_1MIN, CPU_5MIN fields as strings
  2. Running `parse_output` for `show conn count`, `show clock`, `show memory`, and `show cpu core` each returns correctly structured data matching mock_device_responses.yaml
  3. All five templates have index entries with correct abbreviation syntax and the index passes ordering tests (`pytest tests/test_index_order.py`)
  4. Each template has a .raw/.yml fixture pair with all YAML values quoted as strings, and `pytest tests/` passes with no failures
**Plans**: 2 plans

Plans:
- [ ] 01-01-PLAN.md — Create show cpu, show conn count, show clock templates with index entries and test fixtures
- [ ] 01-02-PLAN.md — Create show memory and show cpu core templates with index entries, test fixtures, and full suite validation

### Phase 2: Upstream Template Replacements
**Goal**: Users can parse four ASA commands that had inadequate upstream templates, with output tailored to ASA 9.8(4) format
**Depends on**: Phase 1
**Requirements**: TMPL-06, TMPL-07, TMPL-08, TMPL-09
**Success Criteria** (what must be TRUE):
  1. Running `parse_output` for `show version` returns VERSION, UPTIME, HOSTNAME, HARDWARE, IMAGE (and additional fields) matching ASA 9.8(4) output
  2. Running `parse_output` for `show resource usage` returns per-row records with RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT fields
  3. Running `parse_output` for `show asp drop` returns per-row records with SECTION, REASON_DESCRIPTION, REASON_CODE, COUNT (row-based design, not upstream's 117-column approach)
  4. Running `parse_output` for `show interface` returns records with 20+ fields including traffic stats, rates, and hardware counters for each interface
  5. All four replacement templates pass `pytest tests/` with new fixtures derived from mock_device_responses.yaml
**Plans**: 2 plans

Plans:
- [ ] 02-01-PLAN.md — Replace show_resource_usage (validate/add fixture) and show_version (extend with MEM_SIZE, ASA_EXTRA, FIREWALL_MODE)
- [ ] 02-02-PLAN.md — Replace show_asp_drop (row-based redesign) and extend show_interface (add hardware counter fields)

### Phase 3: Pipe-Filtered Command Variants
**Goal**: Users can parse three pipe-filtered ASA commands using synthetic command names, completing full get-asa-stats template coverage
**Depends on**: Phase 2
**Requirements**: TMPL-10, TMPL-11, TMPL-12
**Success Criteria** (what must be TRUE):
  1. Running `parse_output(platform="cisco_asa", command="show resource usage detail memory")` returns resource usage rows for memory-related resources
  2. Running `parse_output(platform="cisco_asa", command="show traffic summary")` returns per-interface/direction records with correct Filldown behavior for INTERFACE field
  3. Running `parse_output(platform="cisco_asa", command="show traffic drop")` returns DROP_RATE and TOTAL_DROPPED fields
  4. All three synthetic command names resolve correctly through the index lookup (no pipe characters in template names, directory names, or index entries)
**Plans**: 2 plans

Plans:
- [ ] 03-01-PLAN.md — Create show_traffic_drop and show_resource_usage_detail_memory templates with synthetic naming validation
- [ ] 03-02-PLAN.md — Create show_traffic_summary template with Filldown pattern and full suite validation

## Progress

**Execution Order:**
Phases execute in numeric order: 1 -> 2 -> 3

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Simple New Templates | 2/2 | Complete | 2026-03-17 |
| 2. Upstream Template Replacements | 2/2 | Complete | 2026-03-18 |
| 3. Pipe-Filtered Command Variants | 0/2 | Not started | - |
