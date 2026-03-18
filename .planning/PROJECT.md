# ASA/FTD Templates (Private Fork)

## What This Is

A private fork of ntc-templates with comprehensive Cisco ASA and FTD firewall template coverage for health and performance monitoring. Templates parse CLI output into structured data for use with network automation tools (Ansible, Nornir). Sample output comes from a companion project (`get-asa-stats`) that collects metrics via SSH.

## Core Value

Every ASA and FTD health/performance command used by get-asa-stats has a working TextFSM template with validated test coverage.

## Requirements

### Validated

- ✓ 12 custom cisco_asa templates for get-asa-stats — v1.0
- ✓ Synthetic command naming for pipe-filtered commands — v1.0
- ✓ Row-based design for asp drop parsing — v1.0
- ✓ Filldown pattern for multi-block output — v1.0
- ✓ 19 cisco_ftd templates for FTD cluster commands — v2.0
- ✓ Cluster-aware parsing with per-node NODE field — v2.0
- ✓ Test fixtures for all FTD templates — v2.0
- ✓ All FTD templates registered in index file — v2.0

### Active

(None — both milestones shipped)

### Out of Scope

- Upstream PR to ntc-templates — this is a private fork
- Modifying the ntc-templates parsing engine or test framework
- Non-cluster FTD deployments (single-node) — can extend later
- Numeric type parsing in TextFSM — consumer handles type conversion
- Unit strings in captured values — capture numbers only

## Context

- Shipped v1.0 with 12 cisco_asa templates and v2.0 with 19 cisco_ftd templates
- 4839 tests passing (82 cisco_ftd-specific), zero failures
- Tech stack: TextFSM, Python 3.14, pytest, ntc-templates conventions
- FTD platform: Cisco Secure Firewall 3140 Threat Defense v7.2.3, 3-node cluster
- ASA platform: ASA 9.8(4)
- Source data: `get-asa-stats/mock_device_responses.yaml` (ASA), `get-asa-stats/ftd_device_responses.yaml` (FTD)

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Private fork, not upstream PR | Custom templates tailored to specific versions/commands | ✓ Good |
| Replace existing ASA templates | Ensures consistency with get-asa-stats output format | ✓ Good |
| Synthetic command names for pipe-filtered commands | ntc-templates can't handle pipe characters | ✓ Good |
| Row-based asp drop design | Future-proof vs 117-column approach | ✓ Good |
| New platform cisco_ftd for FTD templates | Different command set and output format from ASA | ✓ Good |
| Filldown NODE as foundational cluster pattern | Consistent per-node identification across all cluster templates | ✓ Good |
| No Continue on cluster header rules | TextFSM Error catch-all fires on same line with Continue | ✓ Good |
| Wide-format matrix for health template | TextFSM cannot easily transpose rows to multiple records | ✓ Good |
| Hyphenated filenames for hyphenated CLI commands | Test framework convention requires matching CLI syntax | ✓ Good |

---
*Last updated: 2026-03-18 after v2.0 milestone*
