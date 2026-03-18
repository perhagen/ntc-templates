# ASA/FTD Templates (Private Fork)

## What This Is

A private fork of ntc-templates focused on comprehensive Cisco ASA firewall template coverage for health and performance monitoring. Templates parse ASA CLI output into structured data for use with network automation tools (Ansible, Nornir). The sample output comes from a companion project (`get-asa-stats`) that collects ASA metrics via SSH.

## Core Value

Every ASA health/performance command used by get-asa-stats has a working TextFSM template with validated test coverage.

## Requirements

### Validated

- ✓ TextFSM template infrastructure — existing (ntc-templates upstream)
- ✓ Template index lookup system — existing
- ✓ Test framework with raw/YAML fixture validation — existing
- ✓ 44 existing cisco_asa templates — existing (will be replaced where overlapping)

### Active

- [ ] Template for `show version` (replace existing)
- [ ] Template for `show clock`
- [ ] Template for `show resource usage detail` (filtered variant)
- [ ] Template for `show memory`
- [ ] Template for `show cpu`
- [ ] Template for `show cpu core`
- [ ] Template for `show asp drop` (replace existing)
- [ ] Template for `show interface` (replace existing, match traffic stats format)
- [ ] Template for `show traffic` (filtered variant)
- [ ] Template for `show conn count`
- [ ] Template for `show resource usage` (replace existing)
- [ ] Template for `show traffic` (drop variant)
- [ ] Test fixtures for all templates using get-asa-stats mock output
- [ ] All templates registered in index file

### Out of Scope

- FTD-specific templates — not needed for current get-asa-stats use case
- Upstream PR to ntc-templates — this is a private fork
- Templates for commands not in get-asa-stats — can be added later
- Modifying the ntc-templates parsing engine or test framework

## Context

- Sample output for all commands exists in `/Users/phagen/src/get-asa-stats/mock_device_responses.yaml`
- ASA Software Version 9.8(4) is the reference platform
- The `show traffic` and `show resource usage detail` commands use pipe filters (`| i`) — template naming and index entries need to account for this
- Existing upstream ASA templates may not match the specific output format from the target ASA model/version
- This fork replaces upstream templates where they exist rather than extending them

## Constraints

- **Compatibility**: Templates must follow ntc-templates conventions (TextFSM syntax, naming, index format, test structure) so the existing test framework works
- **Test data**: Mock output from get-asa-stats serves as the primary test fixture source
- **Platform**: All templates use platform `cisco_asa`

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Private fork, not upstream PR | Custom templates tailored to specific ASA version/commands | — Pending |
| Replace existing templates | Ensures consistency with get-asa-stats output format | — Pending |
| Use mock_device_responses.yaml as test fixtures | Single source of truth for expected output | — Pending |

---
*Last updated: 2026-03-17 after initialization*
