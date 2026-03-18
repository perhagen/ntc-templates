# Project Retrospective

*A living document updated after each milestone. Lessons feed forward into future planning.*

## Milestone: v2.0 — FTD Cluster Templates

**Shipped:** 2026-03-18
**Phases:** 4 | **Plans:** 8 | **Sessions:** 1

### What Was Built
- 19 cisco_ftd TextFSM templates covering all 20 FTD cluster commands
- Cluster-aware parsing infrastructure (Filldown NODE, 3 header format variants)
- Most complex template in project: show_crypto_accelerator_statistics (57 Values, 15 FSM states)
- Wide-format matrix parsing for cluster health/load-monitor aggregate commands
- 82 cisco_ftd-specific tests, 4839 total tests passing

### What Worked
- Autonomous execution: all 4 phases completed without user intervention (discuss -> plan -> execute per phase)
- Wave-based parallel execution kept plans small and focused (2 plans per phase)
- Three-artifact contract (template + index + fixture) from v1.0 scaled perfectly to FTD
- Phase research step caught TextFSM pitfalls (Continue bug, greedy NODE) before execution
- Executor auto-fixed deviations (hyphenated filenames, YAML format) without blocking

### What Was Inefficient
- Researcher agents couldn't write files (permission issue) — required manual file creation in orchestrator
- VALIDATION.md nyquist_compliant never updated to true after execution (documentation gap across all 4 phases)
- ROADMAP.md plan checkboxes not updated by executor (phases 4, 5, 7 show unchecked despite completion)
- milestone-op init returned v1.0 instead of v2.0 — required workaround via roadmap analyze

### Patterns Established
- Standard cluster header regex: `^\s*(\S+?)(?:\(LOCAL\))?\:\*{5,}` with non-greedy NODE
- No `-> Continue` on TextFSM header rules (Error catch-all conflict)
- Hyphenated CLI commands use hyphens in template filenames
- Summary+per-node pattern uses NODE='Cluster' for aggregate records
- Wide-format STATUS_0/1/2 columns for matrix data that can't be transposed in TextFSM

### Key Lessons
1. TextFSM `-> Continue` on header lines causes Error catch-all to fire — always use direct match
2. Non-greedy `\S+?` is required for NODE to strip (LOCAL) suffix from control-plane node names
3. Phase research is critical for complex domains — catches pitfalls before execution starts
4. Executor deviation handling (Rule 1: auto-fix if intent is clear) prevented blocking on minor issues
5. Test framework auto-discovery means index entries must accompany template+fixture creation

### Cost Observations
- Model mix: ~90% opus (orchestration + execution), ~10% sonnet (research agents)
- Sessions: 1 (full autonomous run)
- Notable: 4 phases executed in single session with autonomous orchestration

---

## Cross-Milestone Trends

### Process Evolution

| Milestone | Sessions | Phases | Key Change |
|-----------|----------|--------|------------|
| v1.0 | 2 | 3 | Established three-artifact workflow, manual phase execution |
| v2.0 | 1 | 4 | Full autonomous execution, wave-based parallelization |

### Cumulative Quality

| Milestone | Tests | Templates | Platform |
|-----------|-------|-----------|----------|
| v1.0 | 4783 | 12 | cisco_asa |
| v2.0 | 4839 | 31 (12 ASA + 19 FTD) | cisco_asa, cisco_ftd |

### Top Lessons (Verified Across Milestones)

1. Three-artifact contract (template + index + fixture) scales reliably across platforms and complexity levels
2. Phase research before planning catches domain-specific pitfalls early
3. Small plans (2 per phase) with clear scope execute faster than large monolithic plans
