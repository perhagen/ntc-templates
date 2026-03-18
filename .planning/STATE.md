---
gsd_state_version: 1.0
milestone: v2.0
milestone_name: FTD Cluster Templates
status: active
stopped_at: Ready for Phase 4 planning
last_updated: "2026-03-18T08:00:00.000Z"
last_activity: 2026-03-18 -- Research, requirements, and roadmap complete
progress:
  total_phases: 4
  completed_phases: 0
  total_plans: 0
  completed_plans: 0
  percent: 0
---

# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-03-18)

**Core value:** Every ASA and FTD health/performance command used by get-asa-stats has a working TextFSM template with validated test coverage.
**Current focus:** v2.0 FTD Cluster Templates — ready for Phase 4 planning

## Current Position

Phase: 4 (FTD Foundation Templates) — not yet planned
Plan: —
Status: Ready for planning
Last activity: 2026-03-18 — Research, requirements, and roadmap complete

Progress: [░░░░░░░░░░] 0%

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

## Accumulated Context

### Decisions

Decisions are logged in PROJECT.md Key Decisions table.
Recent decisions affecting current work:

- v1.0 complete: 12 ASA templates, 4763 tests passing
- v2.0 started: 19 unique FTD templates (20 commands, port-channel shares one)
- Platform: cisco_ftd (already registered, 1 existing template)
- 4 FTD phases: Foundation (5) → Tabular (6) → Multi-Section (4) → Complex (4)
- Cluster exec dropped from template names (handled via index regex)
- Filldown NODE is foundational pattern for cluster-aware templates
- show version uses bracket header format (different from standard cluster headers)
- .venv with python3.14 available for test execution

### Pending Todos

None.

### Blockers/Concerns

None.

## Session Continuity

Last session: 2026-03-18T08:00:00.000Z
Stopped at: Ready for Phase 4 planning
Resume file: None
