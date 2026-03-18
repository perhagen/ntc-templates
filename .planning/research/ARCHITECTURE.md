# Architecture Patterns

**Domain:** ASA/FTD TextFSM templates within ntc-templates
**Researched:** 2026-03-17

## Recommended Architecture

The ntc-templates project uses a three-artifact pattern for every template: a `.textfsm` template file, an index entry, and a test fixture pair (`.raw` + `.yml`). All three must be consistent for a template to work and pass tests. This section documents exactly how these artifacts interconnect and the precise rules for adding or replacing cisco_asa templates.

### Component Boundaries

| Component | Responsibility | Location |
|-----------|---------------|----------|
| Template file | TextFSM parsing definition | `ntc_templates/templates/{platform}_{command}.textfsm` |
| Index file | Maps (platform, command) to template via regex matching | `ntc_templates/templates/index` |
| Test raw file | Sample CLI output from device | `tests/{platform}/{command}/{platform}_{command}.raw` |
| Test YAML file | Expected parsed output (ground truth) | `tests/{platform}/{command}/{platform}_{command}.yml` |
| Parse engine | CliTable + TextFSM lookup and execution | `ntc_templates/parse.py` |

### The Three-Artifact Contract

Every template requires exactly three things to be valid:

1. **Template file** at `ntc_templates/templates/cisco_asa_{command_underscored}.textfsm`
2. **Index entry** in `ntc_templates/templates/index` with regex command matching
3. **Test fixtures** at `tests/cisco_asa/{command_underscored}/cisco_asa_{command_underscored}.raw` and `.yml`

If any artifact is missing, a test will fail:
- Missing template: `parse_output()` raises `ParsingException`
- Missing index entry: CliTable cannot find the template
- Missing test fixtures: `test_testcases_exists.py` fails
- Missing `.yml` for a `.raw`: `test_structured_data_against_parsed_reference_files.py` fails

## File Naming Conventions

### Template Files

**Pattern:** `cisco_asa_{command_with_underscores}.textfsm`

Spaces in the command become underscores. Hyphens in command keywords are preserved.

| CLI Command | Template Filename |
|------------|-------------------|
| `show version` | `cisco_asa_show_version.textfsm` |
| `show asp drop` | `cisco_asa_show_asp_drop.textfsm` |
| `show resource usage` | `cisco_asa_show_resource_usage.textfsm` |
| `show interface` | `cisco_asa_show_interface.textfsm` |
| `show cpu usage detailed` | `cisco_asa_show_cpu_usage_detailed.textfsm` |
| `show access-list brief` | `cisco_asa_show_access-list_brief.textfsm` |

### Test Directory Structure

**Pattern:** `tests/cisco_asa/{command_with_underscores}/`

The test directory name matches the command portion of the template filename (everything after `cisco_asa_`).

| Template | Test Directory |
|----------|---------------|
| `cisco_asa_show_version.textfsm` | `tests/cisco_asa/show_version/` |
| `cisco_asa_show_asp_drop.textfsm` | `tests/cisco_asa/show_asp_drop/` |
| `cisco_asa_show_resource_usage.textfsm` | `tests/cisco_asa/show_resource_usage/` |

### Test Fixture Files

**Pattern:** `tests/cisco_asa/{command}/{platform}_{command}.raw` and `.yml`

Multiple test cases use suffixed names:
- `cisco_asa_show_version.raw` (primary)
- `cisco_asa_show_version2.raw` (variant)
- `cisco_asa_show_version_firepower.raw` (descriptive variant)

Each `.raw` file MUST have a corresponding `.yml` file with identical name (minus extension).

### YAML Fixture Format

```yaml
---
parsed_sample:
  - key_one: "value1"
    key_two: "value2"
  - key_one: "value3"
    key_two: "value4"
```

Critical rules:
- Top-level key is always `parsed_sample`
- Value is a list of dictionaries
- All values are **strings** (even numeric ones: `"12345"` not `12345`)
- Keys are **lowercase** versions of the TextFSM Value names
- Empty/unmatched values are empty strings: `""`
- List-type Values become actual YAML lists

## Index File Format

### Structure

The index file is CSV with four columns:

```
Template, Hostname, Platform, Command
```

- **Template:** One or more `.textfsm` filenames (colon-separated for multi-template entries)
- **Hostname:** Regex pattern matching device hostname (almost always `.*`)
- **Platform:** Regex pattern matching the platform string (e.g., `cisco_asa`, `cisco_(asa|ftd)`)
- **Command:** Regex pattern with `[[]]` abbreviation syntax for command completion

### Command Abbreviation Syntax

The `[[]]` notation enables command abbreviation matching:

```
sh[[ow]] ver[[sion]]
```

This expands to a regex that matches `sh`, `sho`, `show`, `show v`, `show ve`, ..., `show version`.

Specifically, `abc[[xyz]]` expands to `abc(x(y(z)?)?)?`.

### Ordering Rules (enforced by `test_index_order.py`)

Within the cisco_asa section of the index:

1. **Platform sections** appear in alphabetical order
2. Within a platform, entries are ordered by **template name length** (longest first)
3. When template name lengths are equal, order **alphabetically**

This ordering ensures the most specific command matches first. Example from actual index:

```
cisco_asa_show_running-config_object-group_service.textfsm  (52 chars)
cisco_asa_show_running-config_all_crypto_map.textfsm        (48 chars)
...
cisco_asa_show_version.textfsm                               (30 chars)
cisco_asa_show_route.textfsm                                 (28 chars)
cisco_asa_dir.textfsm                                        (19 chars)
```

### Existing cisco_asa Index Entries (relevant to project)

Templates that already exist and will be **replaced**:

| Index Entry | Command Regex | Notes |
|------------|---------------|-------|
| `cisco_asa_show_version.textfsm` | `sh[[ow]] ver[[sion]]` | Replace |
| `cisco_asa_show_asp_drop.textfsm` | `sh[[ow]] asp d[[rop]]` | Replace |
| `cisco_asa_show_interface.textfsm` | `sh[[ow]] int[[erface]]` | Replace |
| `cisco_asa_show_resource_usage.textfsm` | `sh[[ow]] res[[ource]] u[[sage]]` | Replace |

Templates that are **new** (no existing index entry):

| Command | Proposed Template Name | Notes |
|---------|----------------------|-------|
| `show clock` | `cisco_asa_show_clock.textfsm` | Straightforward |
| `show memory` | `cisco_asa_show_memory.textfsm` | Straightforward |
| `show cpu` | `cisco_asa_show_cpu.textfsm` | Straightforward |
| `show cpu core` | `cisco_asa_show_cpu_core.textfsm` | Straightforward |
| `show conn count` | `cisco_asa_show_conn_count.textfsm` | Straightforward |
| `show resource usage detail \| i ...` | See pipe-filtered section | Complex |
| `show traffic \| i ...` | See pipe-filtered section | Complex |

## Pipe-Filtered Commands: The Key Architecture Decision

### The Problem

The project needs templates for commands with pipe filters:
- `show resource usage detail | i Resource|memory`
- `show traffic | i 1 minute|Data|side`
- `show traffic | i drop`

The ntc-templates index currently has **zero** pipe-filtered commands. The `[[]]` abbreviation syntax does not support regex inside brackets, and pipe characters in the Command column would need regex escaping.

### How the Test Framework Derives Commands

This is the critical code path (from `test_structured_data_against_parsed_reference_files.py`):

```python
parts = os.path.normpath(raw_file).split(os.sep)
platform = parts[1]        # "cisco_asa"
command = " ".join(parts[2].split("_"))  # directory name -> command
```

The test directory name `show_resource_usage` becomes command string `show resource usage`, which is matched against the index regex.

For pipe-filtered commands, **the directory name must produce a command string that matches the index regex**. But pipe (`|`) and `i` filter syntax cannot be naturally encoded in a directory name using only underscores.

### Recommended Approach: Separate Templates for Filtered Output

Do NOT try to encode pipe-filtered commands in the index. Instead, create templates that parse the **filtered output** under a descriptive command name that the index can match.

**Option A (Recommended): Treat filtered output as a distinct command variant**

For `show resource usage detail | i Resource|memory`:
- Template: `cisco_asa_show_resource_usage_detail_memory.textfsm`
- Directory: `tests/cisco_asa/show_resource_usage_detail_memory/`
- Index command: `sh[[ow]] res[[ource]] u[[sage]] d[[etail]] m[[emory]]`
- Actual invocation in automation: call `parse_output(platform="cisco_asa", command="show resource usage detail memory", data=<filtered_output>)`

For `show traffic | i 1 minute|Data|side`:
- Template: `cisco_asa_show_traffic_summary.textfsm`
- Directory: `tests/cisco_asa/show_traffic_summary/`
- Index command: `sh[[ow]] tra[[ffic]] su[[mmary]]`

For `show traffic | i drop`:
- Template: `cisco_asa_show_traffic_drop.textfsm`
- Directory: `tests/cisco_asa/show_traffic_drop/`
- Index command: `sh[[ow]] tra[[ffic]] dr[[op]]`

**Why this approach:**
- Follows existing ntc-templates conventions exactly
- No framework modifications needed
- Test framework works unmodified
- Caller (get-asa-stats) just needs to use the synthetic command name when calling `parse_output()`
- Index ordering tests pass without special handling

**Option B (Not recommended): Literal pipe in index regex**

Would require escaping in the Command column regex and encoding in directory names. The test framework's `" ".join(parts[2].split("_"))` would not correctly reconstruct a pipe-filtered command. Would require modifying test infrastructure, which is out of scope.

## Data Flow

### Parse Flow for Template Lookup

```
parse_output(platform="cisco_asa", command="show version", data=<raw>)
  -> CliTable(index_file="ntc_templates/templates/index")
  -> CliTable.ParseCmd(data, {"Platform": "cisco_asa", "Command": "show version"})
     -> Index regex match: "sh[[ow]] ver[[sion]]" matches "show version"
     -> Template: cisco_asa_show_version.textfsm
     -> TextFSM parses raw output using template rules
  -> Returns list of dicts with UPPERCASE keys lowercased
```

### Test Validation Flow

```
tests/cisco_asa/show_version/cisco_asa_show_version.raw
  -> test discovers .raw file via glob
  -> extracts platform="cisco_asa" from path[1]
  -> extracts command="show version" from path[2] (underscores to spaces)
  -> calls parse_output(platform, command, raw_data)
  -> compares result against cisco_asa_show_version.yml["parsed_sample"]
  -> asserts: entry count matches, keys match, values match
```

## Patterns to Follow

### Pattern 1: Tabular Data (Multi-Row Output)

**What:** Commands that produce a table of entries (one row per resource, interface, etc.)
**When:** `show resource usage`, `show cpu core`
**Template approach:** Use `Record` action to emit one dict per row

```
Value Required RESOURCE (.+?)
Value CURRENT (\d+)

Start
  ^header_line -> Start_record

Start_record
  ^${RESOURCE}\s+${CURRENT}\s+... -> Record
```

**YAML output:** List of dicts, one per row.

### Pattern 2: Single-Block Output

**What:** Commands producing one block of data
**When:** `show version`, `show memory`, `show cpu`, `show conn count`, `show clock`
**Template approach:** Values accumulate across lines, single implicit record at EOF

```
Value VERSION (\S+)
Value HOSTNAME (\S+)

Start
  ^.*Version\s+${VERSION}
  ^${HOSTNAME} up
```

**YAML output:** List with exactly one dict.

### Pattern 3: Hard-Coded Drop Counters

**What:** `show asp drop` with one Value per known counter name
**When:** Output has many possible named counters; each gets its own column
**Template approach:** One Value declaration per counter, regex matches counter name explicitly

**Note:** The existing upstream `show asp drop` template uses this pattern with 100+ Value declarations. This is fragile -- new ASA versions can add counters that cause `Error` state matches. The replacement template should either use a row-based approach or be careful about the `Error` catch-all.

### Pattern 4: Replace-in-Place

**What:** Replacing an existing upstream template
**When:** Existing template does not match target ASA version output format
**Steps:**
1. Overwrite the `.textfsm` file (same filename)
2. Replace test fixtures (same directory, new `.raw`/`.yml` content)
3. Index entry unchanged (same command regex)
4. Run full test suite to catch regressions in other cisco_asa templates

## Anti-Patterns to Avoid

### Anti-Pattern 1: Modifying Test Infrastructure

**What:** Changing `test_structured_data_against_parsed_reference_files.py` or `test_index_order.py`
**Why bad:** Breaks all 900+ existing templates. Out of scope per PROJECT.md.
**Instead:** Work within existing conventions. Use synthetic command names for pipe-filtered commands.

### Anti-Pattern 2: Loose Error Handling in Templates

**What:** Omitting `^. -> Error` catch-all at end of state
**Why bad:** Unmatched lines silently ignored, template appears to work but misses data
**Instead:** Always include `^. -> Error` as the last rule in each state. Test with real device output to catch unhandled lines.

### Anti-Pattern 3: Hard-Coded Value per Counter (for variable-length output)

**What:** Using the `show asp drop` approach (one Value per counter name) for variable output
**Why bad:** Brittle across ASA versions. Adding a counter requires template change.
**Instead:** For counters/resources with variable entries, use row-based parsing (`-> Record`). The existing `show resource usage` template demonstrates this well.

### Anti-Pattern 4: Non-String Values in YAML Fixtures

**What:** Using `12345` instead of `"12345"` in `.yml` files
**Why bad:** TextFSM always returns strings. YAML auto-typing creates type mismatches.
**Instead:** Always quote values in YAML fixtures: `current: "12345"`

## Suggested Build Order for Templates

Build order is driven by two factors: dependencies (simpler templates inform patterns for complex ones) and the index ordering constraint (longer template names must appear before shorter ones within the platform section).

### Phase 1: Simple Single-Block Templates (no existing template to replace)

These are the easiest -- new templates with straightforward output formats.

1. **`show clock`** -- Simplest possible template (one line, few values)
2. **`show memory`** -- Simple single-block, few values
3. **`show cpu`** -- Simple single-block, one line
4. **`show conn count`** -- Simple single-block, one line
5. **`show cpu core`** -- Multi-row tabular, simple format

Each one follows the full three-artifact workflow: template, index entry, test fixtures.

### Phase 2: Replace Existing Templates

These require more care because existing test fixtures must be replaced and the index entry already exists.

6. **`show version`** -- Replace existing. Complex template but well-understood format.
7. **`show resource usage`** -- Replace existing. Tabular format, straightforward.
8. **`show asp drop`** -- Replace existing. Architecture decision needed (row-based vs hard-coded values).
9. **`show interface`** -- Replace existing. Most complex template; many value captures, multiple interface types.

### Phase 3: Pipe-Filtered Command Variants (new, with synthetic names)

These require the synthetic command naming approach and are the most novel.

10. **`show resource usage detail memory`** (synthetic for `show resource usage detail | i Resource|memory`)
11. **`show traffic summary`** (synthetic for `show traffic | i 1 minute|Data|side`)
12. **`show traffic drop`** (synthetic for `show traffic | i drop`)

### Index Ordering Impact

When adding new entries, they must be inserted at the correct position within the cisco_asa block. The ordering rule is by template name length (longest first), then alphabetical when equal length.

New templates sorted by name length (longest first):
```
cisco_asa_show_resource_usage_detail_memory.textfsm  (48 chars) -- insert near top
cisco_asa_show_traffic_summary.textfsm               (38 chars) -- insert mid-section
cisco_asa_show_traffic_drop.textfsm                  (35 chars) -- insert mid-section
cisco_asa_show_conn_count.textfsm                    (33 chars) -- insert mid-section
cisco_asa_show_cpu_core.textfsm                      (31 chars) -- insert near existing
cisco_asa_show_memory.textfsm                        (30 chars) -- insert near show_version
cisco_asa_show_clock.textfsm                         (29 chars) -- insert near show_route
cisco_asa_show_cpu.textfsm                           (27 chars) -- insert near bottom
```

## Scalability Considerations

| Concern | This Project | Future |
|---------|-------------|--------|
| Number of templates | 44 existing + ~12 new = ~56 cisco_asa templates | Manageable |
| Index file size | ~250 entries currently. Adding 8 new entries is trivial | No concern |
| Test runtime | Each template adds 1-3 test cases. Parametrized tests scale linearly | No concern |
| Template maintainability | Replace fragile hard-coded templates with row-based where possible | Reduces future maintenance |

## Sources

- Direct inspection of `ntc_templates/templates/index` (file format, ordering rules, existing entries)
- Direct inspection of `tests/test_structured_data_against_parsed_reference_files.py` (command derivation from path)
- Direct inspection of `tests/test_index_order.py` (ordering enforcement rules)
- Direct inspection of `tests/test_testcases_exists.py` (fixture requirement enforcement)
- Direct inspection of existing cisco_asa templates (patterns: show_version, show_resource_usage, show_asp_drop, show_interface)
- Direct inspection of `mock_device_responses.yaml` (target commands and output formats)
- Confidence: **HIGH** -- all findings from direct codebase inspection, no external sources needed

---

*Architecture analysis: 2026-03-17*
