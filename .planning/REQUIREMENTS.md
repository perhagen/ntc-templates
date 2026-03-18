# Requirements: ASA/FTD Templates (Private Fork)

**Defined:** 2026-03-17
**Core Value:** Every ASA health/performance command used by get-asa-stats has a working TextFSM template with validated test coverage.

## v1 Requirements

Requirements for initial release. Each maps to roadmap phases.

### Simple New Templates

- [x] **TMPL-01**: TextFSM template for `show cpu` capturing CPU_5SEC, CPU_1MIN, CPU_5MIN
- [x] **TMPL-02**: TextFSM template for `show conn count` capturing CURRENT, MOST_USED
- [x] **TMPL-03**: TextFSM template for `show clock` capturing TIME, TIMEZONE, DAY_OF_WEEK, MONTH, DAY, YEAR
- [x] **TMPL-04**: TextFSM template for `show memory` capturing FREE_MEMORY, FREE_MEMORY_PERCENT, USED_MEMORY, USED_MEMORY_PERCENT, TOTAL_MEMORY
- [x] **TMPL-05**: TextFSM template for `show cpu core` capturing CORE, CPU_5SEC, CPU_1MIN, CPU_5MIN per core

### Upstream Template Replacements

- [x] **TMPL-06**: Replacement TextFSM template for `show version` capturing VERSION, UPTIME, HOSTNAME, HARDWARE, IMAGE (plus nice-to-have fields)
- [x] **TMPL-07**: Replacement TextFSM template for `show resource usage` capturing RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT per row
- [x] **TMPL-08**: Replacement TextFSM template for `show asp drop` using row-based design with SECTION, REASON_DESCRIPTION, REASON_CODE, COUNT per drop reason
- [x] **TMPL-09**: Replacement TextFSM template for `show interface` capturing 20+ fields including traffic stats, rates, and hardware counters

### Pipe-Filtered Command Variants

- [x] **TMPL-10**: TextFSM template for `show resource usage detail memory` (synthetic name for `show resource usage detail | i Resource|memory`)
- [x] **TMPL-11**: TextFSM template for `show traffic summary` (synthetic name for `show traffic | i 1 minute|Data|side`) with Filldown for INTERFACE
- [x] **TMPL-12**: TextFSM template for `show traffic drop` (synthetic name for `show traffic | i drop`) capturing DROP_RATE, TOTAL_DROPPED

### Index and Test Infrastructure

- [x] **INFR-01**: All 12 templates registered in `ntc_templates/templates/index` with correct ordering (longest filename first) and abbreviation syntax
- [x] **INFR-02**: Test fixture pair (.raw + .yml) for each template using mock output from get-asa-stats
- [x] **INFR-03**: All YAML fixture values quoted as strings per ntc-templates convention
- [x] **INFR-04**: All templates pass `pytest tests/` including index order, fixture existence, and structured data validation tests

## v2 Requirements — FTD Cluster Templates

19 TextFSM templates for 20 Cisco FTD commands (port-channel 10/20 share one template).
Platform: cisco_ftd. Source: ftd_device_responses.yaml.

### Foundation Templates (Phase 4)

- [ ] **FTD-01**: TextFSM template for `show time` capturing UTC, LOCALTIME
- [ ] **FTD-02**: TextFSM template for `show version` with NODE, MODEL, UUID, LSP_VERSION, VDB_VERSION (bracket header format)
- [ ] **FTD-03**: TextFSM template for `show cluster cpu usage` with NODE, CPU_5SEC, CPU_1MIN, CPU_5MIN (summary + per-node)
- [ ] **FTD-04**: TextFSM template for `show cluster memory` with NODE, FREE_MEMORY, FREE_PERCENT, USED_MEMORY, USED_PERCENT, TOTAL_MEMORY
- [ ] **FTD-05**: TextFSM template for `show crypto accelerator usage` with NODE, IPSEC_SSL_CORES, IPSEC_SSL_UTILIZATION, ASYMMETRIC_CORES, ASYMMETRIC_UTILIZATION

### Tabular Cluster Templates (Phase 5)

- [ ] **FTD-06**: TextFSM template for `show cpu core` with NODE, CORE, CPU_5SEC, CPU_1MIN, CPU_5MIN (28 cores × 3 nodes)
- [ ] **FTD-07**: TextFSM template for `show asp drop` with NODE, SECTION, NAME, SHORT_NAME, COUNT (row-based with Filldown)
- [ ] **FTD-08**: TextFSM template for `show cluster resource usage` with NODE, RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT
- [ ] **FTD-09**: TextFSM template for `show cluster info packet-distribution` with UNIT, TOTAL_RCVD, FWD, LOCALLY_PROCESSED
- [ ] **FTD-10**: TextFSM template for `show snort tls-offload tracker` with NODE + 14 counter fields per node
- [ ] **FTD-11**: TextFSM template for `show cluster conn count` with NODE + connection count fields (summary + per-node)

### Multi-Section Templates (Phase 6)

- [ ] **FTD-12**: TextFSM template for `show snort statistics` with NODE + packet/flow/misc counter fields (3 sections per node)
- [ ] **FTD-13**: TextFSM template for `show asp inspect-dp snort` with NODE, ID, PID, CPU fields, CONNS, SEGS_PKTS, STATUS
- [ ] **FTD-14**: TextFSM template for `show interface` with NODE + 20+ fields (port-channel 10 and 20 share this template)
- [ ] **FTD-15**: TextFSM template for `show traffic drop` (synthetic name for `show traffic | include drop`)

### Complex Templates (Phase 7)

- [ ] **FTD-16**: TextFSM template for `show route` with NODE + standard routing table fields
- [ ] **FTD-17**: TextFSM template for `show cluster info load-monitor` with unit mapping + interval tables
- [ ] **FTD-18**: TextFSM template for `show cluster info health` with member mapping, interface/service health matrices
- [ ] **FTD-19**: TextFSM template for `show crypto accelerator statistics` with NODE + capability/global/per-accelerator fields

### FTD Index and Test Infrastructure

- [ ] **FTD-INFR-01**: All 19 FTD templates registered in index with correct ordering (longest filename first) and abbreviation syntax
- [ ] **FTD-INFR-02**: Test fixture pair (.raw + .yml) for each template using FTD output from ftd_device_responses.yaml
- [ ] **FTD-INFR-03**: All YAML fixture values quoted as strings per ntc-templates convention
- [ ] **FTD-INFR-04**: All FTD templates pass `pytest tests/` including index order, fixture existence, and structured data validation
- [ ] **FTD-INFR-05**: Cluster-aware templates include NODE field identifying the source cluster node

## Out of Scope

| Feature | Reason |
|---------|--------|
| Upstream PR to ntc-templates | Private fork — custom templates for specific versions |
| Numeric type parsing in TextFSM | Anti-feature — consumer handles type conversion |
| Unit strings in captured values | Capture numbers only; units are implicit |
| Non-cluster FTD deployments | Can extend later; current data is cluster-only |
| ASA template modifications | v1.0 is complete |
| Modifying ntc-templates test framework | Must work within existing framework |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| TMPL-01 | Phase 1 | Complete |
| TMPL-02 | Phase 1 | Complete |
| TMPL-03 | Phase 1 | Complete |
| TMPL-04 | Phase 1 | Complete |
| TMPL-05 | Phase 1 | Complete |
| TMPL-06 | Phase 2 | Complete |
| TMPL-07 | Phase 2 | Complete |
| TMPL-08 | Phase 2 | Complete |
| TMPL-09 | Phase 2 | Complete |
| TMPL-10 | Phase 3 | Complete |
| TMPL-11 | Phase 3 | Complete |
| TMPL-12 | Phase 3 | Complete |
| INFR-01 | Phase 1 | Complete |
| INFR-02 | Phase 1 | Complete |
| INFR-03 | Phase 1 | Complete |
| INFR-04 | Phase 1 | Complete |
| FTD-01 | Phase 4 | — |
| FTD-02 | Phase 4 | — |
| FTD-03 | Phase 4 | — |
| FTD-04 | Phase 4 | — |
| FTD-05 | Phase 4 | — |
| FTD-06 | Phase 5 | — |
| FTD-07 | Phase 5 | — |
| FTD-08 | Phase 5 | — |
| FTD-09 | Phase 5 | — |
| FTD-10 | Phase 5 | — |
| FTD-11 | Phase 5 | — |
| FTD-12 | Phase 6 | — |
| FTD-13 | Phase 6 | — |
| FTD-14 | Phase 6 | — |
| FTD-15 | Phase 6 | — |
| FTD-16 | Phase 7 | — |
| FTD-17 | Phase 7 | — |
| FTD-18 | Phase 7 | — |
| FTD-19 | Phase 7 | — |
| FTD-INFR-01 | Phase 4 | — |
| FTD-INFR-02 | Phase 4 | — |
| FTD-INFR-03 | Phase 4 | — |
| FTD-INFR-04 | Phase 4 | — |
| FTD-INFR-05 | Phase 4 | — |

**Coverage:**
- v1 requirements: 16 total, 16 complete ✓
- v2 requirements: 24 total (19 templates + 5 infrastructure)
- Mapped to phases: 24
- Unmapped: 0 ✓

---
*Requirements defined: 2026-03-17*
*Last updated: 2026-03-18 after v2.0 FTD requirements definition*
