# Milestones

## v2.0 FTD Cluster Templates (Shipped: 2026-03-18)

**Phases completed:** 4 phases (4-7), 8 plans
**Timeline:** 2026-03-18 (single day)
**Files changed:** 110 files, +5310/-484 lines

**Key accomplishments:**
- Established cisco_ftd platform with 19 TextFSM templates covering all 20 FTD cluster commands
- Created cluster-aware parsing patterns: Filldown NODE, bracket headers, summary+per-node blocks
- Built the most complex template in the project: show_crypto_accelerator_statistics (57 Values, 15 FSM states, 187 lines)
- Delivered wide-format matrix parsing for health/load-monitor cluster-aggregate commands
- Full test coverage: 82 cisco_ftd-specific tests, 4839 total tests passing

**Archive:** [v2.0-ROADMAP.md](milestones/v2.0-ROADMAP.md) | [v2.0-REQUIREMENTS.md](milestones/v2.0-REQUIREMENTS.md)

---

## v1.0 ASA Templates (Shipped: 2026-03-18)

**Phases completed:** 3 phases (1-3), 6 plans
**Timeline:** 2026-03-17 to 2026-03-18

**Key accomplishments:**
- Created 12 cisco_asa TextFSM templates for get-asa-stats health monitoring
- Established three-artifact workflow (template + index entry + fixture pair)
- Synthetic command naming pattern for pipe-filtered commands
- Row-based design for asp drop parsing (future-proof vs wide columns)

---
