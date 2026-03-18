---
phase: 7
slug: ftd-complex-templates
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-18
---

# Phase 7 — Validation Strategy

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
| 07-01-01 | 01 | 1 | FTD-16, FTD-17 | fixture | `poetry run pytest tests/cisco_ftd/show_route/ tests/cisco_ftd/show_cluster_info_load-monitor/ -x -q` | ❌ W0 | ⬜ pending |
| 07-02-01 | 02 | 2 | FTD-18, FTD-19 | fixture | `poetry run pytest tests/cisco_ftd/show_cluster_info_health/ tests/cisco_ftd/show_crypto_accelerator_statistics/ -x -q` | ❌ W0 | ⬜ pending |
| 07-ALL | ALL | ALL | ALL | index+suite | `poetry run pytest tests/ -x -q` | ✅ | ⬜ pending |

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
