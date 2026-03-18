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

## v2 Requirements

Deferred to future release. Tracked but not in current roadmap.

### Extended Coverage

- **EXT-01**: FTD-specific templates for commands unique to FTD
- **EXT-02**: Additional ASA commands beyond get-asa-stats scope
- **EXT-03**: Backward compatibility with all upstream test fixtures for replaced templates

## Out of Scope

| Feature | Reason |
|---------|--------|
| Upstream PR to ntc-templates | Private fork — custom templates for specific ASA version |
| Numeric type parsing in TextFSM | Anti-feature — consumer handles type conversion |
| Unit strings in captured values | Capture numbers only; units are implicit |
| Combined templates for filtered/unfiltered variants | Synthetic names keep templates simple |
| Modifying ntc-templates test framework | Must work within existing framework |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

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

**Coverage:**
- v1 requirements: 16 total
- Mapped to phases: 16
- Unmapped: 0 ✓

---
*Requirements defined: 2026-03-17*
*Last updated: 2026-03-17 after initial definition*
