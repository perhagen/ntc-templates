---
phase: 4
slug: ftd-foundation-templates
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-18
---

# Phase 4 — Validation Strategy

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
| 04-01-01 | 01 | 1 | FTD-01 | fixture | `poetry run pytest tests/cisco_ftd/show_time/ -x -q` | ❌ W0 | ⬜ pending |
| 04-01-02 | 01 | 1 | FTD-02 | fixture | `poetry run pytest tests/cisco_ftd/show_version/ -x -q` | ❌ W0 | ⬜ pending |
| 04-01-03 | 01 | 1 | FTD-03 | fixture | `poetry run pytest tests/cisco_ftd/show_cluster_cpu_usage/ -x -q` | ❌ W0 | ⬜ pending |
| 04-02-01 | 02 | 2 | FTD-04 | fixture | `poetry run pytest tests/cisco_ftd/show_cluster_memory/ -x -q` | ❌ W0 | ⬜ pending |
| 04-02-02 | 02 | 2 | FTD-05 | fixture | `poetry run pytest tests/cisco_ftd/show_crypto_accelerator_usage/ -x -q` | ❌ W0 | ⬜ pending |
| 04-ALL | ALL | ALL | FTD-INFR-01..05 | index+suite | `poetry run pytest tests/ -x -q` | ✅ | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

*Existing infrastructure covers all phase requirements.* Test framework auto-discovers new templates via fixture pairs. No new test files needed.

---

## Manual-Only Verifications

*All phase behaviors have automated verification.* TextFSM template parsing is fully testable via fixtures.

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 30s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
