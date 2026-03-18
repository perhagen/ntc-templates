# ASA/FTD Templates (Private Fork)

## What This Is

A private fork of ntc-templates focused on comprehensive Cisco ASA and FTD firewall template coverage for health and performance monitoring. Templates parse CLI output into structured data for use with network automation tools (Ansible, Nornir). Sample output comes from a companion project (`get-asa-stats`) that collects metrics via SSH.

## Core Value

Every ASA and FTD health/performance command used by get-asa-stats has a working TextFSM template with validated test coverage.

## Current Milestone: v2.0 FTD Cluster Templates

**Goal:** Add 20 TextFSM templates for Cisco FTD Firepower Threat Defense commands, covering a 3-node FP3140 cluster running FTD v7.2.3.

**Target features:**
- Templates for all 20 FTD commands in ftd_device_responses.yaml
- Cluster-aware parsing (per-node output blocks with fp3140-N headers)
- Platform: `cisco_ftd`
- Test fixtures derived from ftd_device_responses.yaml and ftd-examples.txt

## Requirements

### Validated

- ✓ TextFSM template infrastructure — existing (ntc-templates upstream)
- ✓ Template index lookup system — existing
- ✓ Test framework with raw/YAML fixture validation — existing
- ✓ 44 existing cisco_asa templates — existing
- ✓ 12 custom cisco_asa templates for get-asa-stats (v1.0)
- ✓ Synthetic command naming for pipe-filtered commands (v1.0)
- ✓ Row-based design for asp drop parsing (v1.0)
- ✓ Filldown pattern for multi-block output (v1.0)

### Active

- [ ] 20 cisco_ftd templates for FTD cluster commands
- [ ] Test fixtures for all FTD templates using ftd_device_responses.yaml
- [ ] All FTD templates registered in index file
- [ ] Cluster-aware parsing with per-node NODE field

### Out of Scope

- Upstream PR to ntc-templates — this is a private fork
- Modifying the ntc-templates parsing engine or test framework
- Non-cluster FTD deployments (single-node) — can extend later
- ASA template modifications — v1.0 is complete

## Context

- FTD sample output exists in `/Users/phagen/src/get-asa-stats/ftd_device_responses.yaml`
- Additional test data in `/Users/phagen/src/get-asa-stats/ftd-examples.txt`
- FTD platform: Cisco Secure Firewall 3140 Threat Defense v7.2.3, 3-node cluster
- Many commands use `cluster exec` prefix with per-node output blocks (fp3140-1, fp3140-2, fp3140-3)
- Some commands have cluster summary sections followed by per-node detail
- `show traffic | include drop` uses pipe filter — synthetic naming pattern from v1.0 applies
- The ntc-templates project has no existing cisco_ftd templates — all are new

## Constraints

- **Compatibility**: Templates must follow ntc-templates conventions (TextFSM syntax, naming, index format, test structure)
- **Test data**: ftd_device_responses.yaml and ftd-examples.txt serve as test fixture sources
- **Platform**: All FTD templates use platform `cisco_ftd`
- **Convention**: Follow patterns established in v1.0 ASA templates (string values, index ordering, YAML quoting)

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Private fork, not upstream PR | Custom templates tailored to specific versions/commands | ✓ Good |
| Replace existing ASA templates | Ensures consistency with get-asa-stats output format | ✓ Good |
| Use mock_device_responses.yaml as test fixtures | Single source of truth for expected output | ✓ Good |
| Synthetic command names for pipe-filtered commands | ntc-templates can't handle pipe characters | ✓ Good |
| Row-based asp drop design | Future-proof vs 117-column approach | ✓ Good |
| New platform cisco_ftd for FTD templates | Different command set and output format from ASA | — Pending |

---
*Last updated: 2026-03-18 after v1.0 completion, v2.0 milestone start*
