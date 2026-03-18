---
gsd_state_version: 1.0
milestone: v1.0
milestone_name: — ASA Templates
status: completed
stopped_at: Completed 07-02-PLAN.md
last_updated: "2026-03-18T09:50:46.826Z"
last_activity: 2026-03-18 — Phase 7 Plan 2 complete, crypto accelerator statistics (20 cisco_ftd total)
progress:
  total_phases: 7
  completed_phases: 7
  total_plans: 14
  completed_plans: 14
  percent: 100
---

# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-03-18)

**Core value:** Every ASA and FTD health/performance command used by get-asa-stats has a working TextFSM template with validated test coverage.
**Current focus:** v2.0 FTD Cluster Templates — COMPLETE

## Current Position

Phase: 7 (FTD Complex Templates) - COMPLETE
Plan: 2 of 2 complete
Status: All 20 cisco_ftd templates complete, v2.0 milestone delivered
Last activity: 2026-03-18 — Phase 7 Plan 2 complete, crypto accelerator statistics (20 cisco_ftd total)

Progress: [██████████] 100%

## Performance Metrics

**Velocity (from v1.0):**
- Total plans completed: 6
- Average duration: 3min
- Total execution time: ~18min

**By Phase (v1.0):**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 01-simple-new-templates | 2 | 6min | 3min |
| 02-upstream-template-replacements | 2 | 9min | 4.5min |
| 03-pipe-filtered-command-variants | 2 | 5min | 2.5min |
| Phase 04 P01 | 4min | 2 tasks | 10 files |
| Phase 04 P02 | 3min | 2 tasks | 7 files |
| Phase 05 P01 | 3min | 2 tasks | 10 files |
| Phase 05 P02 | 5min | 2 tasks | 10 files |
| Phase 06 P01 | 3min | 2 tasks | 7 files |
| Phase 06 P02 | 3min | 2 tasks | 7 files |
| Phase 07 P01 | 4min | 2 tasks | 10 files |
| Phase 07 P02 | 5min | 2 tasks | 4 files |

## Accumulated Context

### Decisions

Decisions are logged in PROJECT.md Key Decisions table.
Recent decisions affecting current work:

- v1.0 complete: 12 ASA templates, 4763 tests passing
- v2.0 started: 19 unique FTD templates (20 commands, port-channel shares one)
- Platform: cisco_ftd (already registered, 1 existing template)
- 4 FTD phases: Foundation (5) -> Tabular (6) -> Multi-Section (4) -> Complex (4)
- Cluster exec dropped from template names (handled via index regex)
- Filldown NODE is foundational pattern for cluster-aware templates
- show version uses bracket header format (different from standard cluster headers)
- .venv with python3.14 available for test execution
- TextFSM Continue on header rules causes Error catch-all; use direct match without Continue
- Non-greedy \S+? required for NODE in standard cluster header to strip (LOCAL) suffix
- Index entries must be added alongside templates+fixtures (test framework auto-discovers)
- [Phase 04]: TextFSM Continue on header rules causes Error catch-all; use direct match without Continue
- [Phase 04]: Non-greedy NODE regex required for standard cluster header to strip (LOCAL) suffix
- [Phase 04]: Index entries must accompany templates+fixtures; test framework auto-discovers
- [Phase 04]: Summary+per-node pattern uses Usage Summary In header to set NODE='Cluster', no Continue needed
- [Phase 05]: CPU values use [\d.]+ regex for decimal percentages (FTD differs from ASA integers)
- [Phase 05]: PEAK/LIMIT fields use \S+ to handle N/A and unlimited mixed-type values
- [Phase 05]: Filldown SECTION with Continue pattern reused from cisco_asa_show_asp_drop
- [Phase 05]: Hyphenated CLI commands (packet-distribution, tls-offload) must use hyphens in filenames for test framework compatibility
- [Phase 05]: Summary record with empty strings for fields absent from cluster-wide aggregate line
- [Phase 06]: Single-record-per-node flattening for counter data when all counter names are unique across sections
- [Phase 06]: Value Required ID to filter Summary rows in asp inspect-dp snort (Summary lacks numeric ID)
- [Phase 06]: CPU parenthetical regex handles variable whitespace in 58% ( 57%|  0%) format
- [Phase 06]: BANDWIDTH/DELAY capture \d+ only (no units) per project convention, differs from ASA
- [Phase 06]: Pipe-filtered templates (show_traffic_drop) have no NODE or cluster header rules
- [Phase 06]: show_interface uses \s+ throughout for mixed tab/space FTD indentation
- [Phase 07]: Wide-format matrix parsing with STATUS_0/1/2 columns for health template
- [Phase 07]: NAME captures first word only for multi-word entries (Unit overall -> Unit, Cluster overall -> Cluster)
- [Phase 07]: INTERVAL captured via ^${INTERVAL}: regex on section header lines for Filldown
- [Phase 07]: load-monitor and health are native cluster commands (no NODE field, no cluster-exec prefix)
- [Phase 07]: Nested bracket headers need ^\s*\[ prefix for variable indentation after YAML block scalar stripping
- [Phase 07]: HMAC -> Record Start transition cycle handles both next-accelerator and next-node transitions
- [Phase 07]: 57 Values (14 Filldown + 1 Required + 42 per-accelerator) across 15 FSM states for crypto accel stats

### Pending Todos

None.

### Blockers/Concerns

None.

## Session Continuity

Last session: 2026-03-18T09:45:46Z
Stopped at: Completed 07-02-PLAN.md
Resume file: None
