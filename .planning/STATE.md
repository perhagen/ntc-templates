---
gsd_state_version: 1.0
milestone: v1.0
milestone_name: — ASA Templates
status: Active — ready for Plan 2
stopped_at: Completed 04-01-PLAN.md
last_updated: "2026-03-18T08:05:29.462Z"
last_activity: 2026-03-18 — 3 FTD foundation templates with fixtures and index entries
progress:
  total_phases: 7
  completed_phases: 3
  total_plans: 8
  completed_plans: 7
  percent: 88
---

# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-03-18)

**Core value:** Every ASA and FTD health/performance command used by get-asa-stats has a working TextFSM template with validated test coverage.
**Current focus:** v2.0 FTD Cluster Templates — Phase 4 Plan 1 complete

## Current Position

Phase: 4 (FTD Foundation Templates)
Plan: 1 of 2 complete
Status: Active — ready for Plan 2
Last activity: 2026-03-18 — 3 FTD foundation templates with fixtures and index entries

Progress: [█████████░] 88%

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

### Pending Todos

None.

### Blockers/Concerns

None.

## Session Continuity

Last session: 2026-03-18T08:05:22.906Z
Stopped at: Completed 04-01-PLAN.md
Resume file: None
