---
gsd_state_version: 1.0
milestone: v1.0
milestone_name: — ASA Templates
status: in-progress
stopped_at: Completed 05-01-PLAN.md
last_updated: "2026-03-18T08:33:17Z"
last_activity: 2026-03-18 — Phase 5 Plan 1 complete, 3 tabular cluster templates (125 records)
progress:
  total_phases: 7
  completed_phases: 4
  total_plans: 10
  completed_plans: 9
  percent: 90
---

# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-03-18)

**Core value:** Every ASA and FTD health/performance command used by get-asa-stats has a working TextFSM template with validated test coverage.
**Current focus:** v2.0 FTD Cluster Templates — Phase 5 in progress

## Current Position

Phase: 5 (FTD Tabular Cluster Templates)
Plan: 1 of 2 complete
Status: Plan 1 done — 3 tabular templates (cpu_core, asp_drop, cluster_resource_usage)
Last activity: 2026-03-18 — Phase 5 Plan 1 complete, 3 tabular cluster templates (125 records)

Progress: [█████████░] 90%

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

### Pending Todos

None.

### Blockers/Concerns

None.

## Session Continuity

Last session: 2026-03-18T08:33:17Z
Stopped at: Completed 05-01-PLAN.md
Resume file: None
