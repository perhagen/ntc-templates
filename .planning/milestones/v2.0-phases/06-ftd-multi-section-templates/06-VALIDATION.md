---
phase: 6
slug: ftd-multi-section-templates
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-18
---

# Phase 6 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 7.x |
| **Config file** | pyproject.toml |
| **Quick run command** | `poetry run pytest tests/cisco_ftd/ -x -q` |
| **Full suite command** | `poetry run pytest tests/ -x -q` |
| **Estimated runtime** | ~30 seconds |

---

## Sampling Rate

- **After every task commit:** Run `poetry run pytest tests/cisco_ftd/ -x -q`
- **After every plan wave:** Run `poetry run pytest tests/ -x -q`
- **Before `/gsd:verify-work`:** Full suite must be green
- **Max feedback latency:** 30 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 06-01-01 | 01 | 1 | FTD-12, FTD-13 | fixture | `poetry run pytest tests/cisco_ftd/show_snort_statistics/ tests/cisco_ftd/show_asp_inspect-dp_snort/ -x -q` | ❌ W0 | ⬜ pending |
| 06-02-01 | 02 | 2 | FTD-14, FTD-15 | fixture | `poetry run pytest tests/cisco_ftd/show_interface/ tests/cisco_ftd/show_traffic_drop/ -x -q` | ❌ W0 | ⬜ pending |
| 06-ALL | ALL | ALL | ALL | index+suite | `poetry run pytest tests/ -x -q` | ✅ | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

*Existing infrastructure covers all phase requirements.*

---

## Manual-Only Verifications

*All phase behaviors have automated verification.*

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 30s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
