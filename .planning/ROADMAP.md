# Roadmap: ASA/FTD Templates (Private Fork)

## Overview

This project delivers TextFSM templates for Cisco ASA and FTD firewall health monitoring commands. v1.0 (Phases 1-3) delivered 12 cisco_asa templates. v2.0 (Phases 4-7) adds 19 cisco_ftd templates for a 3-node FP3140 cluster running FTD v7.2.3, covering all 20 FTD commands from ftd_device_responses.yaml. Each phase produces fully tested, index-registered templates that parse CLI output into structured data for get-asa-stats.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3, ...): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

### v1.0 — ASA Templates (Complete)
- [x] **Phase 1: Simple New Templates** - Five new ASA templates establishing the three-artifact workflow
- [x] **Phase 2: Upstream Template Replacements** - Four replacement ASA templates tuned to ASA 9.8(4)
- [x] **Phase 3: Pipe-Filtered Command Variants** - Three ASA templates using synthetic command names

### v2.0 — FTD Cluster Templates
- [ ] **Phase 4: FTD Foundation Templates** - Five simple FTD templates establishing cluster-aware parsing patterns
- [ ] **Phase 5: FTD Tabular Cluster Templates** - Six tabular multi-row FTD templates with per-node output
- [x] **Phase 6: FTD Multi-Section Templates** - Four FTD templates with multiple sections per node (completed 2026-03-18)
- [ ] **Phase 7: FTD Complex Templates** - Four FTD templates with novel parsing challenges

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
- [x] 01-01-PLAN.md — Create show cpu, show conn count, show clock templates with index entries and test fixtures
- [x] 01-02-PLAN.md — Create show memory and show cpu core templates with index entries, test fixtures, and full suite validation

### Phase 2: Upstream Template Replacements
**Goal**: Users can parse four ASA commands that had inadequate upstream templates, with output tailored to ASA 9.8(4) format
**Depends on**: Phase 1
**Requirements**: TMPL-06, TMPL-07, TMPL-08, TMPL-09
**Success Criteria** (what must be TRUE):
  1. Running `parse_output` for `show version` returns VERSION, UPTIME, HOSTNAME, HARDWARE, IMAGE (and additional fields) matching ASA 9.8(4) output
  2. Running `parse_output` for `show resource usage` returns per-row records with RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT fields
  3. Running `parse_output` for `show asp drop` returns per-row records with SECTION, REASON_DESCRIPTION, REASON_CODE, COUNT (row-based design)
  4. Running `parse_output` for `show interface` returns records with 20+ fields including traffic stats, rates, and hardware counters
  5. All four replacement templates pass `pytest tests/` with new fixtures derived from mock_device_responses.yaml
**Plans**: 2 plans

Plans:
- [x] 02-01-PLAN.md — Replace show_resource_usage and show_version
- [x] 02-02-PLAN.md — Replace show_asp_drop (row-based redesign) and extend show_interface

### Phase 3: Pipe-Filtered Command Variants
**Goal**: Users can parse three pipe-filtered ASA commands using synthetic command names, completing full get-asa-stats template coverage
**Depends on**: Phase 2
**Requirements**: TMPL-10, TMPL-11, TMPL-12
**Success Criteria** (what must be TRUE):
  1. Running `parse_output(platform="cisco_asa", command="show resource usage detail memory")` returns resource usage rows for memory-related resources
  2. Running `parse_output(platform="cisco_asa", command="show traffic summary")` returns per-interface/direction records with correct Filldown behavior
  3. Running `parse_output(platform="cisco_asa", command="show traffic drop")` returns DROP_RATE and TOTAL_DROPPED fields
  4. All three synthetic command names resolve correctly through the index lookup
**Plans**: 2 plans

Plans:
- [x] 03-01-PLAN.md — Create show_traffic_drop and show_resource_usage_detail_memory templates
- [x] 03-02-PLAN.md — Create show_traffic_summary template with Filldown pattern and full suite validation

### Phase 4: FTD Foundation Templates
**Goal**: Users can parse five basic FTD commands into structured data, establishing cluster-aware parsing patterns (Filldown NODE, bracket headers, summary+per-node blocks) that all subsequent FTD phases build on
**Depends on**: Phase 3 (v1.0 complete)
**Requirements**: FTD-01, FTD-02, FTD-03, FTD-04, FTD-05, FTD-INFR-01, FTD-INFR-02, FTD-INFR-03, FTD-INFR-04, FTD-INFR-05
**Success Criteria** (what must be TRUE):
  1. Running `parse_output(platform="cisco_ftd", command="show time")` returns UTC and LOCALTIME fields
  2. Running `parse_output(platform="cisco_ftd", command="show version")` returns per-node records with NODE, MODEL, UUID, LSP_VERSION, VDB_VERSION
  3. Running `parse_output(platform="cisco_ftd", command="show cluster cpu usage")` returns summary + per-node CPU records with NODE, CPU_5SEC, CPU_1MIN, CPU_5MIN
  4. Running `parse_output(platform="cisco_ftd", command="show cluster memory")` returns summary + per-node memory records
  5. Running `parse_output(platform="cisco_ftd", command="show crypto accelerator usage")` returns per-node crypto utilization records
  6. All five templates registered in index, test fixtures pass `pytest tests/`
**Plans**: 2 plans

Plans:
- [ ] 04-01-PLAN.md — Create show_time, show_version, show_crypto_accelerator_usage templates with all 5 index entries and test fixtures
- [ ] 04-02-PLAN.md — Create show_cluster_cpu_usage and show_cluster_memory templates with test fixtures and full suite validation

### Phase 5: FTD Tabular Cluster Templates
**Goal**: Users can parse six FTD commands that produce tabular multi-row output per cluster node
**Depends on**: Phase 4
**Requirements**: FTD-06, FTD-07, FTD-08, FTD-09, FTD-10, FTD-11
**Success Criteria** (what must be TRUE):
  1. `show cpu core` returns 84 records (28 cores x 3 nodes) with NODE, CORE, CPU_5SEC, CPU_1MIN, CPU_5MIN
  2. `show asp drop` returns per-drop-reason records with NODE, SECTION (Filldown), NAME, SHORT_NAME, COUNT
  3. `show cluster resource usage` returns per-resource records with NODE, RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT
  4. `show cluster info packet-distribution` returns per-unit records with UNIT, TOTAL_RCVD, FWD, LOCALLY_PROCESSED
  5. `show snort tls-offload tracker` returns per-node records with 14 counter fields
  6. `show cluster conn count` returns summary + per-node connection count records
  7. All six templates pass `pytest tests/`
**Plans**: 2 plans

Plans:
- [ ] 05-01-PLAN.md — Create show_cpu_core, show_asp_drop, show_cluster_resource_usage templates with index entries and fixtures
- [ ] 05-02-PLAN.md — Create show_cluster_info_packet_distribution, show_snort_tls_offload_tracker, show_cluster_conn_count templates with full suite validation

### Phase 6: FTD Multi-Section Templates
**Goal**: Users can parse four FTD commands with multiple distinct sections per node or pipe-filtered output
**Depends on**: Phase 5
**Requirements**: FTD-12, FTD-13, FTD-14, FTD-15
**Success Criteria** (what must be TRUE):
  1. `show snort statistics` returns per-node records with packet/flow/misc counter fields across 3 sections
  2. `show asp inspect-dp snort` returns per-instance records with NODE, ID, PID, CPU_TOTAL, CPU_USR, CPU_SYS, CONNS, SEGS_PKTS, STATUS
  3. `show interface` handles both port-channel 10 and 20 with per-node records containing 20+ fields
  4. `show traffic drop` (synthetic name) captures drop rate lines from pipe-filtered output
  5. All four templates pass `pytest tests/`
**Plans**: 2 plans

Plans:
- [ ] 06-01-PLAN.md — Create show_snort_statistics and show_asp_inspect-dp_snort templates with index entries and fixtures
- [ ] 06-02-PLAN.md — Create show_interface and show_traffic_drop templates with full suite validation

### Phase 7: FTD Complex Templates
**Goal**: Users can parse four FTD commands with novel parsing challenges — routing tables, matrix formats, deeply nested hierarchical output
**Depends on**: Phase 6
**Requirements**: FTD-16, FTD-17, FTD-18, FTD-19
**Success Criteria** (what must be TRUE):
  1. `show route` returns per-route records with NODE + standard routing table fields (handles empty routing tables gracefully)
  2. `show cluster info load-monitor` returns records with unit mapping and per-interval metrics
  3. `show cluster info health` captures member mapping, interface health, service health, and cluster overall status
  4. `show crypto accelerator statistics` returns per-accelerator records with capability/global/per-accelerator statistics
  5. All four templates pass `pytest tests/`
**Plans**: 2 plans

Plans:
- [ ] 07-01-PLAN.md — Create show_route, show_cluster_info_load-monitor, and show_cluster_info_health templates with fixtures
- [ ] 07-02-PLAN.md — Create show_crypto_accelerator_statistics template with fixtures and full suite validation

## Progress

**Execution Order:**
Phases execute in numeric order: 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 7

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Simple New Templates | 2/2 | Complete | 2026-03-17 |
| 2. Upstream Template Replacements | 2/2 | Complete | 2026-03-18 |
| 3. Pipe-Filtered Command Variants | 2/2 | Complete | 2026-03-18 |
| 4. FTD Foundation Templates | 0/2 | Not Started | |
| 5. FTD Tabular Cluster Templates | 0/2 | Not Started | |
| 6. FTD Multi-Section Templates | 2/2 | Complete   | 2026-03-18 |
| 7. FTD Complex Templates | 0/2 | Not Started | |
