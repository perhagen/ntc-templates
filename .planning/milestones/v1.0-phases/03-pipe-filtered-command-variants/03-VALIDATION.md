---
phase: 3
slug: pipe-filtered-command-variants
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-18
---

# Phase 3 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest (via Poetry) |
| **Config file** | `pyproject.toml` [tool.pytest.ini_options] |
| **Quick run command** | `pytest tests/test_index_order.py tests/test_testcases_exists.py -x -q` |
| **Full suite command** | `pytest tests/ -x -q` |
| **Estimated runtime** | ~30 seconds |

---

## Sampling Rate

- **After every task commit:** Run `pytest tests/test_index_order.py tests/test_testcases_exists.py -x -q`
- **After every plan wave:** Run `pytest tests/ -x -q`
- **Before `/gsd:verify-work`:** Full suite must be green
- **Max feedback latency:** 30 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 03-01 | 01 | 1 | TMPL-12 | integration | `pytest tests/ -k "cisco_asa_show_traffic_drop" -x` | ❌ W0 | ⬜ pending |
| 03-02 | 01 | 1 | TMPL-10 | integration | `pytest tests/ -k "cisco_asa_show_resource_usage_detail_memory" -x` | ❌ W0 | ⬜ pending |
| 03-03 | 01 | 1 | TMPL-11 | integration | `pytest tests/ -k "cisco_asa_show_traffic_summary" -x` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] Test fixtures (.raw + .yml pairs) created for all 3 templates
- [ ] Poetry environment verified working

*Existing test infrastructure covers all phase requirements — no new test framework needed.*

---

## Manual-Only Verifications

*All phase behaviors have automated verification.*

---

## Validation Sign-Off

- [ ] All tasks have automated verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 30s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
