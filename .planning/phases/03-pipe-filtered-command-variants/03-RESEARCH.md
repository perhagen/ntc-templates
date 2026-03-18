# Phase 3: Pipe-Filtered Command Variants - Research

**Researched:** 2026-03-17
**Domain:** TextFSM templates for pipe-filtered Cisco ASA commands using synthetic command names
**Confidence:** HIGH

## Summary

Phase 3 delivers three TextFSM templates for ASA commands that use `| i` (include) pipe filters. Since the ntc-templates framework cannot handle pipe characters in template names, directory names, or index entries, each template is registered under a synthetic "clean" command name. The get-asa-stats caller invokes `parse_output()` with the synthetic name rather than the actual pipe-filtered command string. This approach was validated architecturally in prior phases and has zero ntc-templates precedent -- these will be the first pipe-filtered command templates in the project.

The three templates span three different TextFSM complexity levels: single-record at EOF (show traffic drop), tabular multi-row (show resource usage detail memory), and Filldown multi-row (show traffic summary). The Filldown pattern for show_traffic_summary is the most unusual parsing pattern in the project -- the interface name appears only on the first direction line (`in`) and must carry forward to the second (`out`). Existing Filldown examples in the codebase (show_asp_drop SECTION, show_access-list_brief ACL_NAME) provide working reference patterns.

**Primary recommendation:** Build show_traffic_drop first (simplest, validates synthetic naming end-to-end), then show_resource_usage_detail_memory (familiar tabular pattern), then show_traffic_summary (Filldown, most complex). Validate `parse_output()` lookup with the first template before building all three.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- `show resource usage detail | i Resource|memory` -> synthetic: `show resource usage detail memory`
- `show traffic | i 1 minute|Data|side` -> synthetic: `show traffic summary`
- `show traffic | i drop` -> synthetic: `show traffic drop`
- Template files: `cisco_asa_show_resource_usage_detail_memory.textfsm`, `cisco_asa_show_traffic_summary.textfsm`, `cisco_asa_show_traffic_drop.textfsm`
- The get-asa-stats caller invokes `parse_output()` with the synthetic name, not the actual pipe-filtered command
- Validate with one end-to-end `parse_output()` call before building all three
- show traffic drop: Two fields (DROP_RATE, TOTAL_DROPPED), single record at EOF, simplest -- build first
- show traffic summary: Fields INTERFACE (Filldown), DIRECTION, plus rate stats; each direction line emits `-> Record`
- show resource usage detail memory: New independent template (not an alias), fields RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT per row

### Claude's Discretion
- Exact regex patterns for all templates
- Index entry abbreviation breakpoints (following existing ASA patterns)
- How to structure the Filldown state machine for show_traffic_summary
- Whether to include additional fields beyond the minimum for each template

### Deferred Ideas (OUT OF SCOPE)
- FTD-specific templates (cisco_ftd platform) -- new milestone after v1 completion
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| TMPL-10 | TextFSM template for `show resource usage detail memory` (synthetic for `show resource usage detail \| i Resource\|memory`) | Existing `show_resource_usage.textfsm` provides exact pattern; mock data shows same tabular format with header + data rows; fields: RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT |
| TMPL-11 | TextFSM template for `show traffic summary` (synthetic for `show traffic \| i 1 minute\|Data\|side`) with Filldown for INTERFACE | Mock data shows interface name on `in` line only, `out` line omits it; Filldown pattern proven in 6+ existing ASA templates; fields: INTERFACE, DIRECTION, ONEMIN_RATE, FIVEMIN_RATE |
| TMPL-12 | TextFSM template for `show traffic drop` (synthetic for `show traffic \| i drop`) | Two-line output; fields DROP_RATE, TOTAL_DROPPED; single record at EOF (no Record action); simplest template in phase |
</phase_requirements>

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| TextFSM | >= 1.1.0 | Template parsing engine | ntc-templates core dependency |
| ntc-templates | fork | Template collection + index + CliTable lookup | Project framework |
| Python | 3.14 (project .venv) | Test execution and parse_output() calls | Established in Phase 1 |
| pytest | project-installed | Test runner for fixture validation | ntc-templates CI standard |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| ntc_templates.parse.parse_output | built-in | End-to-end template lookup + parsing | Validate synthetic name lookup works |

**Installation:** No new dependencies. Use existing `.venv` from Phase 1.

## Architecture Patterns

### Three-Artifact Contract (unchanged from prior phases)

Every template requires exactly three artifacts:
1. Template file: `ntc_templates/templates/cisco_asa_show_{command}.textfsm`
2. Index entry: in `ntc_templates/templates/index` with `[[]]` abbreviation syntax
3. Test fixture pair: `tests/cisco_asa/{command}/cisco_asa_show_{command}.raw` + `.yml`

### Synthetic Command Name Mapping

| Actual CLI Command | Synthetic Name | Template File | Test Directory |
|-------------------|---------------|---------------|----------------|
| `show resource usage detail \| i Resource\|memory` | `show resource usage detail memory` | `cisco_asa_show_resource_usage_detail_memory.textfsm` | `tests/cisco_asa/show_resource_usage_detail_memory/` |
| `show traffic \| i 1 minute\|Data\|side` | `show traffic summary` | `cisco_asa_show_traffic_summary.textfsm` | `tests/cisco_asa/show_traffic_summary/` |
| `show traffic \| i drop` | `show traffic drop` | `cisco_asa_show_traffic_drop.textfsm` | `tests/cisco_asa/show_traffic_drop/` |

### Index Entry Positions (by template filename length, longest first)

New entries to insert into the cisco_asa block:

| Template | Filename Length | Insert After |
|----------|----------------|-------------|
| `cisco_asa_show_resource_usage_detail_memory.textfsm` | 50 chars | Line 211 (after `show_running-config_object-group_service` at 52) |
| `cisco_asa_show_traffic_summary.textfsm` | 38 chars | Line 229 (near `show_access-list_brief` at 38, alphabetically after) |
| `cisco_asa_show_traffic_drop.textfsm` | 35 chars | Line 232 (near `show_resource_usage` at 35, alphabetically after) |

**IMPORTANT:** These positions are approximate. The exact insertion point must be determined by measuring filename character count (excluding path, including `.textfsm` extension) and finding the correct position where entries transition from longer to shorter names. When two filenames have equal length, alphabetical order applies.

### Pattern: Tabular Multi-Row (show resource usage detail memory)

Identical to the existing `show_resource_usage.textfsm` pattern:

```
Value Required RESOURCE (.+?)
Value CURRENT (\d+)
Value PEAK (\d+)
Value LIMIT (\S+)
Value DENIED (\d+)
Value CONTEXT (.+?)

Start
  ^Resource\s+Current\s+Peak\s+Limit\s+Denied\s+Context\s*$$ -> Start_record
  ^\s*$$
  ^. -> Error

Start_record
  ^\s*${RESOURCE}\s+${CURRENT}\s+${PEAK}\s+${LIMIT}\s+${DENIED}\s+${CONTEXT}\s*$$ -> Record
  ^\s*$$
  ^.* -> Error "LINE NOT FOUND"
```

Source: existing `cisco_asa_show_resource_usage.textfsm` in the codebase. The filtered output has the same header line and tabular format, just fewer rows.

### Pattern: Single-Record at EOF (show traffic drop)

Two-line output, values accumulate, single implicit record at EOF:

```
Value DROP_RATE (\d+)
Value TOTAL_DROPPED (\d+)

Start
  ^\s+Packet\s+drop\s+rate:\s+${DROP_RATE}\s+pkts/sec
  ^\s+Total\s+packets\s+dropped:\s+${TOTAL_DROPPED}
  ^\s*$$
  ^. -> Error
```

No `-> Record` action needed. TextFSM emits the accumulated values as a single record at EOF. This matches the established single-block pattern from `show_conn_count.textfsm` and `show_cpu.textfsm`.

### Pattern: Filldown Multi-Row (show traffic summary)

The most complex template. Mock output:

```
                                      Data     Data
Interface                         side  1 minute     5 minute
--------------------------------------------------------------
inside                              in  12500 Mbps   12000 Mbps
                                   out  15000 Mbps   14500 Mbps
outside                             in  11000 Mbps   10500 Mbps
                                   out  13500 Mbps   13000 Mbps
```

The interface name appears only on the `in` direction line. The `out` line has leading whitespace where the interface name would be. `Value Filldown INTERFACE` carries the interface name forward.

Template structure:

```
Value Filldown INTERFACE (\S+)
Value Required DIRECTION (in|out)
Value ONEMIN_RATE (\d+)
Value FIVEMIN_RATE (\d+)

Start
  ^\s*Data\s+Data -> Header
  ^\s*$$
  ^. -> Error

Header
  ^Interface -> Data
  ^-+ -> Data
  ^\s*$$

Data
  ^${INTERFACE}\s+${DIRECTION}\s+${ONEMIN_RATE}\s+Mbps\s+${FIVEMIN_RATE}\s+Mbps -> Record
  ^\s+${DIRECTION}\s+${ONEMIN_RATE}\s+Mbps\s+${FIVEMIN_RATE}\s+Mbps -> Record
  ^\s*$$
  ^. -> Error
```

Key design points:
- `Value Filldown INTERFACE` retains the last-matched interface name across records
- The first rule in `Data` matches lines WITH an interface name (the `in` direction)
- The second rule matches lines WITHOUT an interface name (the `out` direction) -- Filldown provides the INTERFACE value
- `Value Required DIRECTION` ensures header/separator lines do not emit empty records
- Both rules use `-> Record` to emit one record per direction line

Reference patterns: `cisco_asa_show_asp_drop.textfsm` uses `Filldown SECTION` identically -- the section name appears on a header line and carries forward to subsequent record lines. `cisco_asa_show_access-list_brief.textfsm` uses `Filldown ACL_NAME` the same way.

### Index Entry Abbreviation Patterns

Following existing ASA entry conventions:

| Template | Index Command Regex |
|----------|-------------------|
| `cisco_asa_show_resource_usage_detail_memory.textfsm` | `sh[[ow]] res[[ource]] u[[sage]] d[[etail]] m[[emory]]` |
| `cisco_asa_show_traffic_summary.textfsm` | `sh[[ow]] tra[[ffic]] su[[mmary]]` |
| `cisco_asa_show_traffic_drop.textfsm` | `sh[[ow]] tra[[ffic]] dr[[op]]` |

Abbreviation breakpoints follow existing patterns: `sh[[ow]]` (standard), `res[[ource]]` (matches existing `show resource usage`), and `tra[[ffic]]` uses 3-char minimum prefix to be unambiguous.

**CRITICAL:** The `show resource usage detail memory` index entry MUST appear BEFORE the existing `show resource usage` entry (line 232). The index matching uses first-match semantics -- the more specific (longer) command must come first. Otherwise `show resource usage detail memory` would match against `sh[[ow]] res[[ource]] u[[sage]]` and use the wrong template.

### Anti-Patterns to Avoid

- **Using `-> Record` in show_traffic_drop:** This is a single-record template. Using Record would either emit nothing (if placed wrong) or emit partial records. Let EOF emit the single record.
- **Omitting Filldown on INTERFACE in show_traffic_summary:** Without Filldown, the `out` direction records would have an empty INTERFACE value.
- **Aliasing show_resource_usage_detail_memory to show_resource_usage:** The CONTEXT.md explicitly says "Create a new independent template, not an alias." Even though the tabular format is identical, a separate template is cleaner and avoids coupling.
- **Using pipe characters anywhere in filenames, directory names, or index entries:** The framework cannot handle them. Synthetic names are the solution.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Filldown state tracking | Manual variable passing between records | TextFSM `Value Filldown` | Built into the engine; manually tracking state across records is error-prone |
| Index regex for pipe commands | Encoding `\|` in index regexes | Synthetic command names | No ntc-templates precedent for pipes; framework test infrastructure cannot reconstruct pipe commands from directory names |
| Template lookup/dispatch | Custom template-loading code | `parse_output(platform, command, data)` | CliTable handles regex matching against the index; custom lookup bypasses abbreviation support |

## Common Pitfalls

### Pitfall 1: Index Ordering for New Entries
**What goes wrong:** New entries inserted at wrong position in the index fail `test_index_order.py`. The sort is by template filename length (longest first), NOT alphabetical.
**Why it happens:** Three new entries must be interleaved among ~49 existing cisco_asa entries.
**How to avoid:** Count the character length of each new template filename (including `.textfsm`). Insert at the position where the surrounding entries have equal or shorter filenames. Run `pytest tests/test_index_order.py -x` immediately after each index edit.
**Warning signs:** CI failure with "Current Command len larger than previous."

### Pitfall 2: Filldown Not Cleared Between Interfaces (show traffic summary)
**What goes wrong:** If the Filldown value is not properly overwritten when a new interface appears, the second interface's records might carry the first interface's name.
**Why it happens:** Filldown retains the value until explicitly overwritten by a new match.
**How to avoid:** The first rule in the Data state matches lines that include the interface name -- this naturally overwrites the Filldown value. Verify with the mock data which has two interfaces (inside, outside) producing four records total.
**Warning signs:** All four records show the same interface name.

### Pitfall 3: Rate Value Extraction Without Units
**What goes wrong:** Capturing "12500 Mbps" instead of just "12500" in the rate fields.
**Why it happens:** The regex captures too broadly.
**How to avoid:** Use `(\d+)` for rate fields, which captures only the numeric portion. The `Mbps` unit follows after whitespace and is not captured. Verify YAML fixture values are purely numeric strings like `"12500"`.
**Warning signs:** Test fixture comparison fails because parsed value includes " Mbps".

### Pitfall 4: Leading Whitespace in Resource Names
**What goes wrong:** The mock data for `show resource usage detail | i Resource|memory` shows ` memory(bytes)` with leading whitespace. The `(.+?)` regex in the RESOURCE field must handle this.
**Why it happens:** The `show resource usage detail` output indents resource names with a leading space.
**How to avoid:** Use `^\s*${RESOURCE}\s+...` pattern (with `\s*` prefix) as the existing `show_resource_usage.textfsm` already does. The `(.+?)` capture will get the resource name without leading whitespace because `\s*` consumes it before the capture group starts.
**Warning signs:** RESOURCE field has a leading space in parsed output.

### Pitfall 5: Synthetic Name Lookup Failure
**What goes wrong:** `parse_output(platform="cisco_asa", command="show resource usage detail memory", data=raw)` returns empty list.
**Why it happens:** Index regex does not match the synthetic command string, or a more general entry matches first.
**How to avoid:** The `show resource usage detail memory` entry must appear BEFORE the existing `show resource usage` entry in the index (longer filename = earlier position). Test with a direct `parse_output()` call before building test fixtures.
**Warning signs:** `parse_output()` returns `[]` for valid raw data.

## Code Examples

### show traffic drop -- Complete Template
```
Value DROP_RATE (\d+)
Value TOTAL_DROPPED (\d+)

Start
  ^\s+Packet\s+drop\s+rate:\s+${DROP_RATE}\s+pkts/sec
  ^\s+Total\s+packets\s+dropped:\s+${TOTAL_DROPPED}
  ^\s*$$
  ^. -> Error
```

Source: derived from mock data in `mock_device_responses.yaml`:
```
    Packet drop rate: 100 pkts/sec
    Total packets dropped: 123456
```

### show traffic drop -- Expected YAML Fixture
```yaml
---
parsed_sample:
  - drop_rate: "100"
    total_dropped: "123456"
```

### show resource usage detail memory -- Expected YAML Fixture
```yaml
---
parsed_sample:
  - context: "System"
    current: "2147483648"
    denied: "0"
    limit: "4294967296"
    peak: "2684354560"
    resource: "memory(bytes)"
  - context: "admin"
    current: "8388608"
    denied: "0"
    limit: "0"
    peak: "16777216"
    resource: "memory(bytes)"
```

Note: YAML keys are alphabetically sorted per existing fixture convention. All values quoted as strings.

### show traffic summary -- Expected YAML Fixture
```yaml
---
parsed_sample:
  - direction: "in"
    fivemin_rate: "12000"
    interface: "inside"
    onemin_rate: "12500"
  - direction: "out"
    fivemin_rate: "14500"
    interface: "inside"
    onemin_rate: "15000"
  - direction: "in"
    fivemin_rate: "10500"
    interface: "outside"
    onemin_rate: "11000"
  - direction: "out"
    fivemin_rate: "13000"
    interface: "outside"
    onemin_rate: "13500"
```

Note: The `interface` field appears in ALL four records (including `out` direction) because Filldown carries the value forward. This is the key validation point.

### Index Entries (all three)
```
cisco_asa_show_resource_usage_detail_memory.textfsm, .*, cisco_asa, sh[[ow]] res[[ource]] u[[sage]] d[[etail]] m[[emory]]
cisco_asa_show_traffic_summary.textfsm, .*, cisco_asa, sh[[ow]] tra[[ffic]] su[[mmary]]
cisco_asa_show_traffic_drop.textfsm, .*, cisco_asa, sh[[ow]] tra[[ffic]] dr[[op]]
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Encode pipe chars in index regex | Synthetic command names | Phase 3 (this project) | First pipe-filtered templates in ntc-templates; clean approach with no framework modifications |
| Single template for filtered+unfiltered | Separate independent templates | Phase 3 decision | Simpler templates, clearer test fixtures, no coupling between filtered and unfiltered variants |

## Open Questions

1. **Header line handling in show_traffic_summary**
   - What we know: The mock output has two header lines ("Data Data" and "Interface ... side ...") plus a separator line of dashes before data lines
   - What's unclear: Whether the template should use separate states for headers vs data, or absorb headers in the Start state
   - Recommendation: Use separate states (Start -> Header -> Data) for clarity. The Header state skips header and separator lines, then Data state processes actual records.

2. **Additional fields beyond minimum for show_traffic_summary**
   - What we know: CONTEXT.md lists INTERFACE, DIRECTION, and rate stats. The mock output has two rate columns (1 minute, 5 minute).
   - What's unclear: Whether field names should be ONEMIN_RATE/FIVEMIN_RATE (matching FEATURES.md) or RATE_1MIN/RATE_5MIN
   - Recommendation: Use ONEMIN_RATE and FIVEMIN_RATE to be consistent with FEATURES.md field specifications and the naming pattern established in show_interface (ONEMIN_IN_PPS, etc).

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest (project-installed in .venv) |
| Config file | pyproject.toml (existing) |
| Quick run command | `.venv/bin/pytest tests/cisco_asa/show_traffic_drop/ -x` |
| Full suite command | `.venv/bin/pytest tests/ -x` |

### Phase Requirements -> Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| TMPL-10 | show resource usage detail memory parses filtered rows | unit | `.venv/bin/pytest tests/cisco_asa/show_resource_usage_detail_memory/ -x` | No -- Wave 0 |
| TMPL-11 | show traffic summary parses interface+direction with Filldown | unit | `.venv/bin/pytest tests/cisco_asa/show_traffic_summary/ -x` | No -- Wave 0 |
| TMPL-12 | show traffic drop parses drop rate and total | unit | `.venv/bin/pytest tests/cisco_asa/show_traffic_drop/ -x` | No -- Wave 0 |

### Sampling Rate
- **Per task commit:** `.venv/bin/pytest tests/cisco_asa/show_traffic_drop/ tests/cisco_asa/show_traffic_summary/ tests/cisco_asa/show_resource_usage_detail_memory/ tests/test_index_order.py -x`
- **Per wave merge:** `.venv/bin/pytest tests/ -x`
- **Phase gate:** Full suite green before `/gsd:verify-work`

### Wave 0 Gaps
- [ ] `tests/cisco_asa/show_traffic_drop/` directory + `.raw` and `.yml` fixtures -- covers TMPL-12
- [ ] `tests/cisco_asa/show_traffic_summary/` directory + `.raw` and `.yml` fixtures -- covers TMPL-11
- [ ] `tests/cisco_asa/show_resource_usage_detail_memory/` directory + `.raw` and `.yml` fixtures -- covers TMPL-10
- [ ] Three template files in `ntc_templates/templates/`
- [ ] Three index entries in `ntc_templates/templates/index`

No framework install needed -- `.venv` with pytest already exists from Phase 1.

## Sources

### Primary (HIGH confidence)
- `mock_device_responses.yaml` -- actual ASA 9.8(4) CLI output for all three pipe-filtered commands (source of truth for raw data and expected fields)
- `ntc_templates/templates/cisco_asa_show_resource_usage.textfsm` -- direct codebase inspection; exact template pattern to replicate for TMPL-10
- `ntc_templates/templates/cisco_asa_show_asp_drop.textfsm` -- direct codebase inspection; Filldown SECTION pattern reference
- `ntc_templates/templates/cisco_asa_show_access-list_brief.textfsm` -- direct codebase inspection; Filldown ACL_NAME pattern reference
- `ntc_templates/templates/cisco_asa_show_conn_count.textfsm` -- direct codebase inspection; single-record at EOF pattern reference
- `ntc_templates/templates/index` (lines 210-255) -- direct inspection of all 49 cisco_asa entries, ordering rules, abbreviation patterns
- `.planning/research/FEATURES.md` -- field specifications for all three commands
- `.planning/research/ARCHITECTURE.md` -- synthetic naming approach, three-artifact contract, index ordering rules
- `.planning/research/PITFALLS.md` -- pipe-filtered naming risks, Filldown pattern, Record misuse

### Secondary (MEDIUM confidence)
- `.planning/phases/01-simple-new-templates/01-CONTEXT.md` -- three-artifact workflow established and validated
- `.planning/phases/02-upstream-template-replacements/02-CONTEXT.md` -- template replacement patterns, Filldown usage in asp_drop

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- inherited from project, no new dependencies
- Architecture: HIGH -- all three patterns have working reference templates in the codebase; synthetic naming approach documented in ARCHITECTURE.md
- Pitfalls: HIGH -- all identified from direct codebase inspection and prior phase experience
- Filldown pattern: HIGH -- 6+ existing Filldown templates in cisco_asa provide working references

**Research date:** 2026-03-17
**Valid until:** 2026-04-17 (stable -- ntc-templates framework does not change)
