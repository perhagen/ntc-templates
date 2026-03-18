---
phase: 5
slug: ftd-tabular-cluster-templates
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-18
---

# Phase 5 — Validation Strategy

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
| 05-01-01 | 01 | 1 | FTD-06 | fixture | `poetry run pytest tests/cisco_ftd/show_cpu_core/ -x -q` | ❌ W0 | ⬜ pending |
| 05-01-02 | 01 | 1 | FTD-07 | fixture | `poetry run pytest tests/cisco_ftd/show_asp_drop/ -x -q` | ❌ W0 | ⬜ pending |
| 05-01-03 | 01 | 1 | FTD-08 | fixture | `poetry run pytest tests/cisco_ftd/show_cluster_resource_usage/ -x -q` | ❌ W0 | ⬜ pending |
| 05-02-01 | 02 | 2 | FTD-09 | fixture | `poetry run pytest tests/cisco_ftd/show_cluster_info_packet_distribution/ -x -q` | ❌ W0 | ⬜ pending |
| 05-02-02 | 02 | 2 | FTD-10 | fixture | `poetry run pytest tests/cisco_ftd/show_snort_tls_offload_tracker/ -x -q` | ❌ W0 | ⬜ pending |
| 05-02-03 | 02 | 2 | FTD-11 | fixture | `poetry run pytest tests/cisco_ftd/show_cluster_conn_count/ -x -q` | ❌ W0 | ⬜ pending |
| 05-ALL | ALL | ALL | ALL | index+suite | `poetry run pytest tests/ -x -q` | ✅ | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

*Existing infrastructure covers all phase requirements.* Test framework auto-discovers new templates via fixture pairs.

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
