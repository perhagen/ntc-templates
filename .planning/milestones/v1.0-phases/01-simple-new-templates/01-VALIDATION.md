---
phase: 1
slug: simple-new-templates
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-17
---

# Phase 1 — Validation Strategy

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
| 01-01 | 01 | 1 | TMPL-01 | integration | `pytest tests/ -k "cisco_asa_show_cpu" -x` | ❌ W0 | ⬜ pending |
| 01-02 | 01 | 1 | TMPL-02 | integration | `pytest tests/ -k "cisco_asa_show_conn_count" -x` | ❌ W0 | ⬜ pending |
| 01-03 | 01 | 1 | TMPL-03 | integration | `pytest tests/ -k "cisco_asa_show_clock" -x` | ❌ W0 | ⬜ pending |
| 01-04 | 01 | 1 | TMPL-04 | integration | `pytest tests/ -k "cisco_asa_show_memory" -x` | ❌ W0 | ⬜ pending |
| 01-05 | 01 | 1 | TMPL-05 | integration | `pytest tests/ -k "cisco_asa_show_cpu_core" -x` | ❌ W0 | ⬜ pending |
| 01-06 | 01 | 1 | INFR-01 | unit | `pytest tests/test_index_order.py -x` | ✅ | ⬜ pending |
| 01-07 | 01 | 1 | INFR-02 | unit | `pytest tests/test_testcases_exists.py -x` | ✅ | ⬜ pending |
| 01-08 | 01 | 1 | INFR-03 | integration | `pytest tests/test_structured_data_against_parsed_reference_files.py -x` | ✅ | ⬜ pending |
| 01-09 | 01 | 1 | INFR-04 | integration | `pytest tests/ -x` | ✅ | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] Test fixtures (.raw + .yml pairs) created for all 5 templates
- [ ] Poetry environment verified working (`poetry run pytest --version`)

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
