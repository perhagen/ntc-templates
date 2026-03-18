# Phase 1: Simple New Templates - Research

**Researched:** 2026-03-17
**Domain:** TextFSM templates for 5 basic ASA health commands within ntc-templates
**Confidence:** HIGH

## Summary

Phase 1 delivers five new TextFSM templates for straightforward ASA commands (`show cpu`, `show conn count`, `show clock`, `show memory`, `show cpu core`), plus their index entries and test fixtures. All five commands produce simple output (1-8 lines) with clear structure, making them ideal for establishing the three-artifact workflow.

The mock device output from `mock_device_responses.yaml` provides exact raw text for each command. All five templates are "new" (no existing upstream template to replace), so there are no backward-compatibility concerns with existing test fixtures. The primary risks are index ordering mistakes and YAML fixture formatting errors.

**Primary recommendation:** Build templates in order of simplest first (show cpu, show conn count, show clock, show memory, show cpu core), validating the full three-artifact contract (template + index entry + test fixtures) on each before proceeding.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
None -- all implementation choices at Claude's discretion.

### Claude's Discretion
All implementation choices are at Claude's discretion -- pure infrastructure phase. Template field names, regex patterns, index abbreviation syntax, and test fixture formatting follow ntc-templates conventions documented in `.planning/research/`.

### Deferred Ideas (OUT OF SCOPE)
None -- discussion stayed within phase scope.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| TMPL-01 | TextFSM template for `show cpu` capturing CPU_5SEC, CPU_1MIN, CPU_5MIN | Exact regex pattern derived from mock output; single-line single-record template |
| TMPL-02 | TextFSM template for `show conn count` capturing CURRENT, MOST_USED | Exact regex pattern derived from mock output; single-line single-record template |
| TMPL-03 | TextFSM template for `show clock` capturing TIME, TIMEZONE, DAY_OF_WEEK, MONTH, DAY, YEAR | Exact regex pattern derived from mock output; single-line single-record template |
| TMPL-04 | TextFSM template for `show memory` capturing FREE_MEMORY, FREE_MEMORY_PERCENT, USED_MEMORY, USED_MEMORY_PERCENT, TOTAL_MEMORY | Regex patterns for 3-line output; single-record template with separator line handling |
| TMPL-05 | TextFSM template for `show cpu core` capturing CORE, CPU_5SEC, CPU_1MIN, CPU_5MIN per core | Multi-record template using Record action; regex similar to show cpu but with Core prefix |
| INFR-01 | All templates registered in index with correct ordering and abbreviation syntax | Exact insertion positions calculated; abbreviation syntax documented for all 5 commands |
| INFR-02 | Test fixture pairs (.raw + .yml) for each template | Raw data from mock_device_responses.yaml; YAML format documented with examples |
| INFR-03 | All YAML fixture values quoted as strings | Convention verified from existing fixtures (show_resource_usage.yml) |
| INFR-04 | All templates pass pytest tests/ | Test framework behavior documented; specific test commands provided |
</phase_requirements>

## Standard Stack

### Core (Inherited -- no choices to make)
| Technology | Purpose | Notes |
|------------|---------|-------|
| TextFSM | Template-based CLI output parsing | Core dependency of ntc-templates |
| Python 3.10+ | Test execution | Project requirement |
| Poetry | Dependency management | Project standard (note: poetry venv may need repair -- broken Python 3.11 symlink detected) |
| pytest | Test runner | Parametrized tests over .raw/.yml pairs |

### Template Authoring Tools
| Tool | Command | When |
|------|---------|------|
| TextFSM CLI | `python -m textfsm <template> <raw_file>` | Quick iteration during development |
| Targeted pytest | `pytest tests/cisco_asa/show_cpu/ -vv` | Validate specific template |
| Index order test | `pytest tests/test_index_order.py -x` | After editing index file |
| Full suite | `pytest tests/` | Final validation before commit |

## Architecture Patterns

### Three-Artifact Contract

Every template requires exactly three artifacts. If any is missing, a test fails.

1. **Template file:** `ntc_templates/templates/cisco_asa_{command}.textfsm`
2. **Index entry:** Line in `ntc_templates/templates/index` with regex command matching
3. **Test fixtures:** `tests/cisco_asa/{command}/cisco_asa_{command}.raw` and `.yml`

### Project Structure (new files only)

```
ntc_templates/templates/
    cisco_asa_show_cpu.textfsm          # NEW
    cisco_asa_show_conn_count.textfsm   # NEW
    cisco_asa_show_clock.textfsm        # NEW
    cisco_asa_show_memory.textfsm       # NEW
    cisco_asa_show_cpu_core.textfsm     # NEW
    index                               # MODIFIED (5 new entries)

tests/cisco_asa/
    show_cpu/                           # NEW directory
        cisco_asa_show_cpu.raw
        cisco_asa_show_cpu.yml
    show_conn_count/                    # NEW directory
        cisco_asa_show_conn_count.raw
        cisco_asa_show_conn_count.yml
    show_clock/                         # NEW directory
        cisco_asa_show_clock.raw
        cisco_asa_show_clock.yml
    show_memory/                        # NEW directory
        cisco_asa_show_memory.raw
        cisco_asa_show_memory.yml
    show_cpu_core/                      # NEW directory
        cisco_asa_show_cpu_core.raw
        cisco_asa_show_cpu_core.yml
```

### Pattern: Single-Record Template (show cpu, show conn count, show clock, show memory)

Single-block output commands do NOT use `Record` actions. Values accumulate across lines and TextFSM emits one record at EOF.

```textfsm
Value FIELD_NAME (regex)

Start
  ^matching line with ${FIELD_NAME}
  ^\s*$$
  ^. -> Error
```

### Pattern: Multi-Record Template (show cpu core)

Multi-record commands use `-> Record` to emit one dict per matched line.

```textfsm
Value Required CORE (\d+)
Value CPU_5SEC (\d+)

Start
  ^Core\s+${CORE}:.*=\s+${CPU_5SEC}%.* -> Record
  ^\s*$$
  ^. -> Error
```

### Anti-Patterns to Avoid
- **Using `Record` in single-output templates:** Causes multiple partial records or empty final record
- **Non-string values in YAML fixtures:** `12345` instead of `"12345"` causes type mismatch failures
- **Missing `^\s*$$` blank line handler:** Unhandled blank lines hit `^. -> Error` and abort parsing
- **Omitting `^. -> Error` catch-all:** Unmatched lines silently ignored; template appears to work but may miss data

## Exact Template Specifications

### Template 1: `cisco_asa_show_cpu.textfsm`

**Mock output:**
```
CPU utilization for 5 seconds = 15%; 1 minute: 12%; 5 minutes: 10%
```

**Template:**
```textfsm
Value CPU_5SEC (\d+)
Value CPU_1MIN (\d+)
Value CPU_5MIN (\d+)

Start
  ^CPU\s+utilization\s+for\s+5\s+seconds\s+=\s+${CPU_5SEC}%;\s+1\s+minute:\s+${CPU_1MIN}%;\s+5\s+minutes:\s+${CPU_5MIN}%
  ^\s*$$
  ^. -> Error
```

**YAML fixture:**
```yaml
---
parsed_sample:
  - cpu_5sec: "15"
    cpu_1min: "12"
    cpu_5min: "10"
```

**Index entry:**
```
cisco_asa_show_cpu.textfsm, .*, cisco_asa, sh[[ow]] cpu
```

**IMPORTANT:** This index entry regex `sh[[ow]] cpu` will also match `show cpu core` and `show cpu usage detailed`. The index is matched top-down with the FIRST match winning. Since entries are ordered longest-first, `show_cpu_usage_detailed.textfsm` (31 chars) and `show_cpu_core.textfsm` (21 chars) both appear before `show_cpu.textfsm` (16 chars), so more-specific commands match first. This is correct behavior.

---

### Template 2: `cisco_asa_show_conn_count.textfsm`

**Mock output:**
```
12345 in use, 234567 most used
```

**Template:**
```textfsm
Value CURRENT (\d+)
Value MOST_USED (\d+)

Start
  ^${CURRENT}\s+in\s+use,\s+${MOST_USED}\s+most\s+used
  ^\s*$$
  ^. -> Error
```

**YAML fixture:**
```yaml
---
parsed_sample:
  - current: "12345"
    most_used: "234567"
```

**Index entry:**
```
cisco_asa_show_conn_count.textfsm, .*, cisco_asa, sh[[ow]] co[[nn]] c[[ount]]
```

---

### Template 3: `cisco_asa_show_clock.textfsm`

**Mock output:**
```
18:20:45.123 UTC Thu Feb 13 2026
```

**Template:**
```textfsm
Value TIME (\S+)
Value TIMEZONE (\S+)
Value DAY_OF_WEEK (\S+)
Value MONTH (\S+)
Value DAY (\d+)
Value YEAR (\d+)

Start
  ^${TIME}\s+${TIMEZONE}\s+${DAY_OF_WEEK}\s+${MONTH}\s+${DAY}\s+${YEAR}
  ^\s*$$
  ^. -> Error
```

**YAML fixture:**
```yaml
---
parsed_sample:
  - time: "18:20:45.123"
    timezone: "UTC"
    day_of_week: "Thu"
    month: "Feb"
    day: "13"
    year: "2026"
```

**Index entry:**
```
cisco_asa_show_clock.textfsm, .*, cisco_asa, sh[[ow]] cl[[ock]]
```

---

### Template 4: `cisco_asa_show_memory.textfsm`

**Mock output:**
```
Free memory:        4294967296 bytes (66%)
Used memory:        2147483648 bytes (34%)
-------------       ----------------
Total memory:       6442450944 bytes (100%)
```

**Template:**
```textfsm
Value FREE_MEMORY (\d+)
Value FREE_MEMORY_PERCENT (\d+)
Value USED_MEMORY (\d+)
Value USED_MEMORY_PERCENT (\d+)
Value TOTAL_MEMORY (\d+)

Start
  ^Free\s+memory:\s+${FREE_MEMORY}\s+bytes\s+\(${FREE_MEMORY_PERCENT}%\)
  ^Used\s+memory:\s+${USED_MEMORY}\s+bytes\s+\(${USED_MEMORY_PERCENT}%\)
  ^Total\s+memory:\s+${TOTAL_MEMORY}\s+bytes
  ^-+\s+-+
  ^\s*$$
  ^. -> Error
```

**YAML fixture:**
```yaml
---
parsed_sample:
  - free_memory: "4294967296"
    free_memory_percent: "66"
    used_memory: "2147483648"
    used_memory_percent: "34"
    total_memory: "6442450944"
```

**Index entry:**
```
cisco_asa_show_memory.textfsm, .*, cisco_asa, sh[[ow]] me[[mory]]
```

---

### Template 5: `cisco_asa_show_cpu_core.textfsm`

**Mock output:**
```
Core 0: CPU utilization for 5 seconds = 18%; 1 minute: 15%; 5 minutes: 12%
Core 1: CPU utilization for 5 seconds = 12%; 1 minute: 9%; 5 minutes: 8%
... (8 cores total)
```

**Template:**
```textfsm
Value Required CORE (\d+)
Value CPU_5SEC (\d+)
Value CPU_1MIN (\d+)
Value CPU_5MIN (\d+)

Start
  ^Core\s+${CORE}:\s+CPU\s+utilization\s+for\s+5\s+seconds\s+=\s+${CPU_5SEC}%;\s+1\s+minute:\s+${CPU_1MIN}%;\s+5\s+minutes:\s+${CPU_5MIN}% -> Record
  ^\s*$$
  ^. -> Error
```

**Note:** Uses `Required` on CORE to prevent empty records. Uses `-> Record` to emit one record per core line.

**YAML fixture:**
```yaml
---
parsed_sample:
  - core: "0"
    cpu_5sec: "18"
    cpu_1min: "15"
    cpu_5min: "12"
  - core: "1"
    cpu_5sec: "12"
    cpu_1min: "9"
    cpu_5min: "8"
  - core: "2"
    cpu_5sec: "16"
    cpu_1min: "13"
    cpu_5min: "11"
  - core: "3"
    cpu_5sec: "14"
    cpu_1min: "11"
    cpu_5min: "9"
  - core: "4"
    cpu_5sec: "13"
    cpu_1min: "10"
    cpu_5min: "8"
  - core: "5"
    cpu_5sec: "15"
    cpu_1min: "12"
    cpu_5min: "10"
  - core: "6"
    cpu_5sec: "17"
    cpu_1min: "14"
    cpu_5min: "11"
  - core: "7"
    cpu_5sec: "11"
    cpu_1min: "8"
    cpu_5min: "7"
```

**Index entry:**
```
cisco_asa_show_cpu_core.textfsm, .*, cisco_asa, sh[[ow]] cpu c[[ore]]
```

## Index Ordering: Exact Insertion Positions

The index ordering rule: within the `cisco_asa` block, entries are sorted by **descending template command length** (everything after `cisco_asa_`). When lengths are equal, alphabetical order applies.

### New Entry Lengths (cmd portion)

| Template | cmd portion | Length |
|----------|-------------|--------|
| `cisco_asa_show_conn_count.textfsm` | `show_conn_count.textfsm` | 23 |
| `cisco_asa_show_cpu_core.textfsm` | `show_cpu_core.textfsm` | 21 |
| `cisco_asa_show_memory.textfsm` | `show_memory.textfsm` | 19 |
| `cisco_asa_show_clock.textfsm` | `show_clock.textfsm` | 18 |
| `cisco_asa_show_cpu.textfsm` | `show_cpu.textfsm` | 16 |

### Insertion Points (relative to existing entries)

```
... (existing entries above, all >= 24 chars)
cisco_asa_show_access-list.textfsm          (24)  <- existing
cisco_asa_show_bgp_summary.textfsm          (24)  <- existing
cisco_asa_show_license_all.textfsm          (24)  <- existing
cisco_asa_show_conn_count.textfsm           (23)  <- NEW (insert here)
cisco_asa_show_interface.textfsm            (22)  <- existing
cisco_asa_show_inventory.textfsm            (22)  <- existing
cisco_asa_show_asp_drop.textfsm             (21)  <- existing
cisco_asa_show_cpu_core.textfsm             (21)  <- NEW (same length as asp_drop, "c" < "f", so before failover but after asp_drop)
cisco_asa_show_failover.textfsm             (21)  <- existing
cisco_asa_show_logging.textfsm              (20)  <- existing
cisco_asa_show_version.textfsm              (20)  <- existing
cisco_asa_show_memory.textfsm               (19)  <- NEW (insert here)
cisco_asa_show_clock.textfsm                (18)  <- NEW (same length as route/xlate)
cisco_asa_show_route.textfsm                (18)  <- existing
cisco_asa_show_xlate.textfsm                (18)  <- existing
cisco_asa_show_name.textfsm                 (17)  <- existing
cisco_asa_show_arp.textfsm                  (16)  <- existing
cisco_asa_show_cpu.textfsm                  (16)  <- NEW (same length as arp/nat, "c" < "n", so between arp and nat)
cisco_asa_show_nat.textfsm                  (16)  <- existing
cisco_asa_ping.textfsm                      (12)  <- existing
cisco_asa_dir.textfsm                       (11)  <- existing
```

### Alphabetical Tie-Breaking Details

When cmd lengths are equal, alphabetical order applies (ascending, i.e., "a" before "z"):

- Length 21: `show_asp_drop` (a) before `show_cpu_core` (c) before `show_failover` (f) -- correct
- Length 18: `show_clock` (c) before `show_route` (r) before `show_xlate` (x) -- correct
- Length 16: `show_arp` (a) before `show_cpu` (c) before `show_nat` (n) -- correct

**Wait -- re-reading the test code more carefully:**

```python
if current_os == prior_os and cmd_len == prior_len and cmd == min(prior_cmd, cmd):
    msg = f"please set {cmd} before {prior_cmd} to be in alphabetical order"
    return False, msg
```

This says: if `cmd == min(prior_cmd, cmd)`, it's an ERROR. That means `cmd` should NOT be alphabetically before `prior_cmd`. In other words, **alphabetically later entries come first** within the same length. Let me re-verify:

- If `cmd` (current) is the minimum of `(prior_cmd, cmd)`, meaning current < prior alphabetically, that's an error.
- So the correct order is: prior comes BEFORE current, and prior < current alphabetically is WRONG.
- Actually: `min(prior_cmd, cmd)` returns the alphabetically-first. If `cmd == min(...)`, then `cmd <= prior_cmd`. The test says this is WRONG, meaning the alphabetically-first should have been placed before (earlier in the file). So: **alphabetically earlier entries should appear first in the file**.

Wait, let me re-read: the error message says "please set {cmd} before {prior_cmd}". If `cmd == min(prior_cmd, cmd)`, then `cmd` is alphabetically first, and the error says `cmd` should come BEFORE `prior_cmd`. But `prior_cmd` is already before `cmd` in the file (prior = earlier line). So the test is catching: "you placed `prior_cmd` before `cmd` in the file, but `cmd` is alphabetically smaller, so `cmd` should have been first." This means: **alphabetically earlier entries first** (ascending order).

Let me verify against the actual index at length 24: `show_access-list` (line 235), `show_bgp_summary` (line 236), `show_license_all` (line 237). Access-list < bgp < license -- ascending. Confirmed: **ascending alphabetical** order for same-length entries.

Corrected ordering for same-length entries:
- Length 21: `show_asp_drop` < `show_cpu_core` < `show_failover` -- ascending, correct
- Length 18: `show_clock` < `show_route` < `show_xlate` -- ascending, correct
- Length 16: `show_arp` < `show_cpu` < `show_nat` -- ascending, correct

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Template validation | Custom test harness | Existing `pytest tests/` framework | Tests template, index, and fixtures in one pass |
| Index regex construction | Manual regex | `[[]]` abbreviation syntax | Standard convention; test_index_order.py validates |
| Raw test data | Synthetic output | `mock_device_responses.yaml` | Actual ASA 9.8(4) output from known source |

## Common Pitfalls

### Pitfall 1: Index Ordering
**What goes wrong:** New entries at wrong position cause `test_index_order.py` to fail.
**Why it happens:** Ordering is by descending cmd length, not alphabetical by command name.
**How to avoid:** Calculate cmd portion length, find correct position, run `pytest tests/test_index_order.py -x` immediately.
**Warning signs:** CI failure with "Current Command len larger than previous."

### Pitfall 2: YAML Values Not Quoted as Strings
**What goes wrong:** `current: 12345` instead of `current: "12345"` causes type mismatch.
**Why it happens:** YAML auto-types unquoted numbers as integers; TextFSM returns strings.
**How to avoid:** Always quote all values in YAML fixtures. Even "0" must be `"0"`.
**Warning signs:** `correct_data_in_entries_test` fails with `entry #0, key: current`.

### Pitfall 3: Missing Blank Line Handler
**What goes wrong:** Template hits `^. -> Error` on empty lines in output.
**Why it happens:** Mock output may have trailing newlines or blank lines between sections.
**How to avoid:** Always include `^\s*$$` rule before `^. -> Error` in every state.
**Warning signs:** `ParsingException` when running template against raw file.

### Pitfall 4: show_cpu Index Regex Too Broad
**What goes wrong:** `sh[[ow]] cpu` matches `show cpu core` and `show cpu usage detailed`.
**Why it happens:** The regex is a prefix match that would match longer commands too.
**How to avoid:** Relies on index ordering (longest first = most specific first). CliTable uses first match, so `show_cpu_core` and `show_cpu_usage_detailed` entries must appear before `show_cpu` in the index. The descending-length ordering guarantees this automatically.
**Warning signs:** `show cpu core` returns results with CPU_5SEC/CPU_1MIN/CPU_5MIN (no CORE field) -- means it matched the `show_cpu` template instead.

### Pitfall 5: Record Action on Single-Record Templates
**What goes wrong:** Adding `-> Record` to show_cpu/show_clock/show_memory produces empty or duplicate records.
**Why it happens:** Single-block templates should let TextFSM emit one record at EOF, not use explicit Record.
**How to avoid:** Only use `-> Record` on `show_cpu_core` (multi-record). All others rely on implicit EOF record.

### Pitfall 6: show_memory Separator Line
**What goes wrong:** The `-------------  ----------------` separator line hits Error catch-all.
**Why it happens:** Template doesn't have a rule to skip the separator.
**How to avoid:** Add explicit rule: `^-+\s+-+` to skip separator lines.

## Code Examples

All patterns verified from existing templates in the codebase:

### Single-Record Template Pattern (from show_version.textfsm)
```textfsm
# Source: ntc_templates/templates/cisco_asa_show_version.textfsm
Value VERSION (\S+)
Value HOSTNAME (\S+)

Start
  ^.*Software\sVersion\s${VERSION}
  ^${HOSTNAME} up ${UPTIME}
  ^\s*$$
  ^. -> Error
```
No `Record` action -- single record emitted at EOF.

### Multi-Record Template Pattern (from show_resource_usage.textfsm)
```textfsm
# Source: ntc_templates/templates/cisco_asa_show_resource_usage.textfsm
Value Required RESOURCE (.+?)
Value CURRENT (\d+)

Start
  ^Resource\s+Current\s+Peak\s+Limit\s+Denied\s+Context\s*$$ -> Start_record
  ^\s*$$
  ^. -> Error

Start_record
  ^${RESOURCE}\s+${CURRENT}\s+... -> Record
  ^\s*$$
  ^.* -> Error "LINE NOT FOUND"
```
Uses `Required` on identifying field. Uses `-> Record` per row.

### YAML Fixture Format (from show_resource_usage.yml)
```yaml
# Source: tests/cisco_asa/show_resource_usage/cisco_asa_show_resource_usage.yml
---
parsed_sample:
  - context: "admin"
    current: "0"
    denied: "0"
    limit: "5"
    peak: "1"
    resource: "Telnet"
```
All values quoted as strings. Keys in lowercase.

### Index Entry Format (from existing cisco_asa entries)
```
# Source: ntc_templates/templates/index, lines 232-250
cisco_asa_show_resource_usage.textfsm, .*, cisco_asa, sh[[ow]] res[[ource]] u[[sage]]
cisco_asa_show_version.textfsm, .*, cisco_asa, sh[[ow]] ver[[sion]]
cisco_asa_show_route.textfsm, .*, cisco_asa, sh[[ow]] ro[[ute]]
```

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest (version managed by poetry) |
| Config file | Uses default pytest discovery |
| Quick run command | `pytest tests/cisco_asa/show_cpu/ -vv` |
| Full suite command | `pytest tests/` |

### Phase Requirements to Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| TMPL-01 | show cpu template parses correctly | integration | `pytest tests/cisco_asa/show_cpu/ -vv` | Wave 0 |
| TMPL-02 | show conn count template parses correctly | integration | `pytest tests/cisco_asa/show_conn_count/ -vv` | Wave 0 |
| TMPL-03 | show clock template parses correctly | integration | `pytest tests/cisco_asa/show_clock/ -vv` | Wave 0 |
| TMPL-04 | show memory template parses correctly | integration | `pytest tests/cisco_asa/show_memory/ -vv` | Wave 0 |
| TMPL-05 | show cpu core template parses correctly | integration | `pytest tests/cisco_asa/show_cpu_core/ -vv` | Wave 0 |
| INFR-01 | Index entries in correct order | unit | `pytest tests/test_index_order.py -x` | Exists |
| INFR-02 | Test fixtures exist for all index entries | unit | `pytest tests/test_testcases_exists.py -x` | Exists |
| INFR-03 | YAML values are strings | integration | Covered by structured data tests | Exists |
| INFR-04 | Full test suite passes | integration | `pytest tests/` | Exists |

### Sampling Rate
- **Per task commit:** `pytest tests/cisco_asa/show_{command}/ -vv && pytest tests/test_index_order.py -x`
- **Per wave merge:** `pytest tests/`
- **Phase gate:** Full suite green before `/gsd:verify-work`

### Wave 0 Gaps
- [ ] `tests/cisco_asa/show_cpu/` directory and fixtures -- covers TMPL-01
- [ ] `tests/cisco_asa/show_conn_count/` directory and fixtures -- covers TMPL-02
- [ ] `tests/cisco_asa/show_clock/` directory and fixtures -- covers TMPL-03
- [ ] `tests/cisco_asa/show_memory/` directory and fixtures -- covers TMPL-04
- [ ] `tests/cisco_asa/show_cpu_core/` directory and fixtures -- covers TMPL-05

Note: The test infrastructure itself exists. Only the per-template fixture directories are missing (they are the deliverables).

## Existing Template Conflict Check

### show cpu vs show cpu usage detailed

The existing `cisco_asa_show_cpu_usage_detailed.textfsm` (line 227 in index) handles `show cpu usage detailed` -- a completely different command with different output format (per-core data path vs control point breakdown). Its field names (`CPU_5_SEC`, `CPU_5_SEC_DP`, `CPU_5_SEC_CP`) differ from the new `show cpu` template (`CPU_5SEC`, `CPU_1MIN`, `CPU_5MIN`). No conflict.

The index regex `sh[[ow]] cpu u[[sage]] d[[etailed]]` requires the `u` character after `cpu`, so it does NOT match plain `show cpu`. And `sh[[ow]] cpu` (the new entry) appears later in the index due to shorter length, so `show cpu usage detailed` correctly matches the more specific entry first.

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| No ASA `show cpu` template | New template (this phase) | Now | Enables CPU monitoring |
| No ASA `show memory` template | New template (this phase) | Now | Enables memory monitoring |
| No ASA `show clock` template | New template (this phase) | Now | Enables time sync checks |
| No ASA `show conn count` template | New template (this phase) | Now | Enables connection monitoring |
| No ASA `show cpu core` template | New template (this phase) | Now | Enables per-core CPU monitoring |

## Open Questions

1. **Poetry environment broken**
   - What we know: `poetry run` fails with "Library not loaded" for Python 3.11
   - What's unclear: Whether tests can run at all in the current environment
   - Recommendation: Fix poetry/Python environment before running tests. May need `poetry env use python3.12` or similar.

2. **show_conn_count abbreviation: "co" vs "conn"**
   - What we know: ASA CLI requires minimum unambiguous prefix. `co` could match `configure`, `copy`, etc.
   - What's unclear: Whether the index regex needs to reflect actual ASA abbreviation rules or just reasonable abbreviations
   - Recommendation: Use `sh[[ow]] co[[nn]] c[[ount]]` -- the `[[]]` syntax is for index matching convenience, not ASA CLI fidelity. Existing patterns like `sh[[ow]] res[[ource]] u[[sage]]` show that reasonable splits are fine.

## Sources

### Primary (HIGH confidence)
- `mock_device_responses.yaml` -- exact ASA 9.8(4) command output for all 5 commands
- `ntc_templates/templates/index` lines 210-250 -- existing cisco_asa entries format and ordering
- `tests/test_index_order.py` -- ordering algorithm (descending length, ascending alphabetical for ties)
- `tests/test_structured_data_against_parsed_reference_files.py` -- test validation logic
- `tests/test_testcases_exists.py` -- fixture directory requirements
- `tests/cisco_asa/show_resource_usage/cisco_asa_show_resource_usage.yml` -- YAML format reference
- `ntc_templates/templates/cisco_asa_show_resource_usage.textfsm` -- multi-record template pattern
- `ntc_templates/templates/cisco_asa_show_version.textfsm` -- single-record template pattern
- `ntc_templates/templates/cisco_asa_show_cpu_usage_detailed.textfsm` -- existing cpu-related template

### Secondary (MEDIUM confidence)
- `.planning/research/ARCHITECTURE.md` -- architecture analysis from prior research
- `.planning/research/PITFALLS.md` -- pitfalls catalog from prior research
- `.planning/research/STACK.md` -- TextFSM syntax reference from prior research

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- inherited from project, no choices needed
- Architecture: HIGH -- all patterns verified from existing codebase templates
- Template specifications: HIGH -- regex patterns derived from exact mock output
- Index ordering: HIGH -- algorithm verified from test source code and existing entries
- Pitfalls: HIGH -- all derived from codebase analysis

**Research date:** 2026-03-17
**Valid until:** 2026-04-17 (stable domain -- TextFSM and ntc-templates conventions change slowly)
