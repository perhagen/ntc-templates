# Technology Stack

**Project:** ASA/FTD TextFSM Templates (Private Fork)
**Researched:** 2026-03-17
**Focus:** TextFSM syntax features and ASA-specific parsing patterns

## Recommended Stack

The stack is already defined by the ntc-templates project. This research focuses on **how to use TextFSM effectively for ASA output** rather than technology selection.

### Core Framework (Inherited)
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| TextFSM | >= 1.1.0 | Template-based CLI output parsing | Project requirement; ntc-templates core dependency |
| Python | 3.10+ | Test execution and parse library | Project requirement |
| Poetry | 1.8.2+ | Dependency management | Project standard |

### Test Framework (Inherited)
| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| pytest | latest | Test runner for template validation | Project standard; parametrized test discovery over `.raw`/`.yml` pairs |
| yamllint | latest | YAML fixture validation | Project standard for CI |

### Template Authoring Tools
| Tool | Purpose | When to Use |
|------|---------|-------------|
| `python -m textfsm <template> <raw_file>` | Quick template testing during development | Every template iteration; fastest feedback loop |
| `tests/test_structured_data_against_parsed_reference_files.py` | Full validation against expected output | After template works manually; confirms exact field values |

## TextFSM Features Relevant to ASA Output

### Value Types and When to Use Them

| Feature | Syntax | ASA Use Case | Priority |
|---------|--------|--------------|----------|
| **Required** | `Value Required NAME (regex)` | `INTERFACE` in `show interface` -- ensures empty records are not emitted for non-matching sections | HIGH -- use on the field that identifies a record |
| **List** | `Value List NAME (regex)` | `INTERFACES` and `SERIAL` in `show version` -- collects multiple matches into an array | MEDIUM -- only needed for `show version` interfaces/serials |
| **Filldown** | `Value Filldown NAME (regex)` | Not needed for target commands | LOW -- ASA health commands don't have parent/child hierarchies |
| **Standard** | `Value NAME (regex)` | Everything else -- single scalar capture per record | HIGH -- the default for 90% of values |

### State Machine Features and ASA Patterns

**Record action** -- Critical for multi-record output:
- `show interface`: Multiple interface blocks. Use `-> Continue.Record` on the interface header line to save the previous record before starting a new one. The existing template demonstrates this pattern.
- `show resource usage`: Multiple rows. Use `-> Record` after each row match.
- `show cpu core`: Multiple core lines. Use `-> Record` after each core match.
- `show asp drop`: Two sections (Frame drop / Flow drop). Use separate states, not Record.

**State transitions** -- Use for structurally distinct sections:
- `show asp drop` has "Frame drop:" and "Flow drop:" sections with different line formats. The existing template uses `Start` and `FLOW` states to handle this. New replacement template should follow same pattern.
- `show traffic | i ...` has a header block then data rows; a single Start state suffices since headers can be skipped with non-capturing rules.

**Continue** -- Match a line multiple times:
- `-> Continue` processes the same line with the next rule. The existing `show interface` template uses `-> Continue.Record` to both record the previous entry and start capturing the interface name from the same line.
- Useful when a single line contains data for multiple Value fields that need different regex patterns.

**Error handling** -- The existing templates use `^. -> Error` as a catch-all:
- This causes TextFSM to raise an exception on any unmatched line. This is the ntc-templates convention and acts as a strictness guarantee.
- Every possible line in the output must have a matching rule, even if it just discards the line.
- Lines to skip explicitly: blank lines (`^\s*$$`), headers, section labels, decorative lines.

### Regex Patterns for ASA-Specific Output

**Numeric values with flexible spacing (column-aligned output):**
```
# ASA uses space-padded columns. Use \s+ between fields, not fixed-width.
# Example: show resource usage
^\s*${RESOURCE}\s+${CURRENT}\s+${PEAK}\s+${LIMIT}\s+${DENIED}\s+${CONTEXT}\s*$$
```

**Percentage values in parenthetical format:**
```
# show cpu: "CPU utilization for 5 seconds = 15%; 1 minute: 12%; 5 minutes: 10%"
# Capture digits before %, ignore the % symbol
Value CPU_5SEC (\d+)
^CPU\s+utilization\s+for\s+5\s+seconds\s+=\s+${CPU_5SEC}%;\s+1\s+minute:\s+${CPU_1MIN}%;\s+5\s+minutes:\s+${CPU_5MIN}%
```

**ASA parenthetical key identifiers:**
```
# show asp drop: "Flow is denied by configured rule (acl-drop)    1234"
# Match on the parenthetical key, not the human-readable description
^.+\(acl-drop\)\s+${ACL_DROP}
```

**Pipe-filtered command output:**
```
# Commands like "show resource usage detail | i Resource|memory" produce
# subset output. Template must handle ONLY the filtered lines, not the
# full command output. This is simpler than parsing full output.
```

## ASA Output Format Quirks

### Quirk 1: Inconsistent Indentation
ASA output uses varying indentation levels within the same command. `show interface` has hardware details at 6-10 spaces, traffic stats at 8 spaces, and rate data at 8 spaces with different sub-indentation. Templates must use `\s+` or `\s*` rather than fixed space counts.

### Quirk 2: Section Headers as State Boundaries
`show asp drop` splits into "Frame drop:" and "Flow drop:" sections. The existing upstream template handles this with separate TextFSM states. The `show interface` output has a "Traffic Statistics" sub-section within each interface block that changes the line format. Both require awareness that ASA output is not just flat tabular data.

### Quirk 3: Named vs Unnamed Interfaces
ASA `show interface` output includes the security zone name in quotes: `Interface Ethernet2/1 ""` (unnamed) vs `Interface GigabitEthernet0/0 "outside"`. Templates must handle both empty and populated zone names. The mock data shows unnamed interfaces with empty quotes.

### Quirk 4: "unlimited" as a Non-Numeric Limit
`show resource usage` uses "unlimited" in the Limit column where other values are numeric. The existing template captures LIMIT as `(\S+)` rather than `(\d+)` to handle this. Any new resource usage template must do the same.

### Quirk 5: Single-Line Commands
`show cpu`, `show conn count`, and `show clock` produce one or two lines of output. These are the simplest templates -- a single match rule with `-> Record` -- but they still need the `^. -> Error` catch-all and blank line handlers.

### Quirk 6: Pipe-Filtered Commands in Index
Commands with `| i` (include filter) need special index entries. The index uses regex matching: `show traffic | i drop` maps differently than `show traffic | i 1 minute`. Template filenames encode the filtered variant (e.g., `cisco_asa_show_traffic_i_drop.textfsm`). The index regex must match the exact command string including the pipe and filter.

### Quirk 7: Column-Aligned Data with Variable-Width Fields
`show resource usage` and `show resource usage detail | i ...` use space-padded columns. Resource names contain spaces and brackets (e.g., "Conns [rate]", "SSH Server"). The regex must handle multi-word resource names, typically by using `.+?` with a trailing `\s+` before the next numeric column.

### Quirk 8: Memory Values as Raw Bytes
`show memory` outputs byte counts as plain integers (e.g., "4294967296 bytes") with a percentage. Templates should capture the raw byte value and percentage separately, letting the consumer do unit conversion.

## Design Decisions for New Templates

### Decision 1: Row-Based vs Column-Based for asp_drop
**Existing approach (column-based):** One Value per drop reason, one record total. 117 Value definitions.
**Better approach for replacement (row-based):** `Value REASON`, `Value SHORT_NAME`, `Value COUNT` with `-> Record` per line. Produces a list of rows.

**Recommendation: Use row-based.** The column-based approach from upstream:
- Requires knowing every possible drop reason at template creation time
- Produces a single record with 100+ fields, most empty
- Cannot handle new drop reasons without template modification
- The mock data shows only a handful of active drop reasons

Row-based produces `[{reason: "...", short_name: "acl-drop", count: "1234"}, ...]` which is more flexible and easier to process.

### Decision 2: Separate Templates for Pipe-Filtered Commands
Commands like `show traffic | i 1 minute|Data|side` and `show resource usage detail | i Resource|memory` are distinct commands from the automation perspective. Each needs its own template file and index entry. The pipe-filtered output is structurally different from the unfiltered output, so templates cannot be shared.

### Decision 3: All Values as Strings
The ntc-templates convention is that **all captured values are strings**, even numeric ones. The test fixtures confirm this: `current: "12345"` not `current: 12345`. The consumer (get-asa-stats) is responsible for type conversion. Do not try to output integers from TextFSM.

### Decision 4: Error Rule Convention
Every state must end with `^. -> Error` (or `^. -> Error "LINE NOT FOUND"`). Some existing templates include the message, some don't. Use `^. -> Error` (without message) for consistency with the majority of upstream templates.

## Test Fixture Conventions

### File Structure
```
tests/
  cisco_asa/
    show_cpu/                              # directory = command with spaces -> underscores
      cisco_asa_show_cpu.raw               # raw CLI output
      cisco_asa_show_cpu.yml               # expected parsed output
      cisco_asa_show_cpu_multicontext.raw  # variant test cases
      cisco_asa_show_cpu_multicontext.yml
```

### YAML Fixture Format
```yaml
---
parsed_sample:
  - field_name: "string value"
    another_field: "123"          # all values are strings
    empty_field: ""               # empty string for unmatched optional values
  - field_name: "second record"   # multiple records = multiple list entries
```

### Test Discovery
The test framework at `tests/test_structured_data_against_parsed_reference_files.py`:
1. Finds all `.raw` files under `tests/`
2. Derives the platform from directory name (`cisco_asa`)
3. Derives the command from subdirectory name (underscores to spaces: `show_cpu` becomes `show cpu`)
4. Parses the `.raw` file using the template looked up via the index
5. Compares against the `.yml` file: same number of records, same keys, same values

### Critical Test Implication
The command derived from the directory name must match an index entry. For pipe-filtered commands, the directory name must encode the full command. For example, `show traffic | i drop` would need a directory like `show_traffic_i_drop` and an index entry that matches `sh[[ow]] tra[[ffic]] | i drop` (or similar).

## Template Development Workflow

1. **Get sample output** from `mock_device_responses.yaml`
2. **Create template file** in `ntc_templates/templates/cisco_asa_show_<command>.textfsm`
3. **Test interactively:** `python -m textfsm <template_file> <raw_file>`
4. **Create test fixtures:** `.raw` file (raw output) and `.yml` file (expected parsed result)
5. **Add index entry** in `ntc_templates/templates/index`
6. **Run pytest** to validate: `pytest tests/test_structured_data_against_parsed_reference_files.py -k cisco_asa_show_<command> -vv`

## Alternatives Considered

| Category | Recommended | Alternative | Why Not |
|----------|-------------|-------------|---------|
| Parser | TextFSM | TTP (Template Text Parser) | ntc-templates is a TextFSM project; changing parser is out of scope |
| Parser | TextFSM | Genie/pyATS parsers | Cisco ecosystem only; ntc-templates is the established standard for multi-vendor |
| asp_drop design | Row-based (REASON/COUNT per record) | Column-based (one Value per drop type) | Column approach doesn't scale; see Design Decision 1 |
| Test data source | mock_device_responses.yaml | Live ASA device | Mock data is available, reproducible, and version-pinned to ASA 9.8(4) |

## Index Entry Syntax Reference

The ntc-templates index uses a specific format with double-bracket abbreviation syntax:
```
template_file.textfsm, .*, cisco_asa, sh[[ow]] ver[[sion]]
```

The `[[...]]` syntax means the bracketed portion is optional, allowing both abbreviated (`sh ver`) and full (`show version`) commands to match. The second field (`.*`) matches any hostname. The third field is the platform.

For pipe-filtered commands, the index regex must include the pipe and filter:
```
cisco_asa_show_traffic_i_drop.textfsm, .*, cisco_asa, sh[[ow]] tra[[ffic]] \| i drop
```

**Note:** The pipe character needs escaping in the index regex since the index file uses regex matching.

## Sources

- Existing ntc-templates codebase analysis (44 cisco_asa templates examined)
- `mock_device_responses.yaml` from get-asa-stats project (ASA 9.8(4) output)
- ntc-templates test framework source code (`tests/test_structured_data_against_parsed_reference_files.py`)
- ntc-templates index file format (observed from existing entries)
- TextFSM documentation (training data, MEDIUM confidence -- syntax features verified against existing working templates in the codebase)
