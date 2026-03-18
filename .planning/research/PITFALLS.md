# Domain Pitfalls

**Domain:** TextFSM templates for Cisco ASA CLI output (ntc-templates fork)
**Researched:** 2026-03-17

## Critical Pitfalls

Mistakes that cause rewrites, broken tests, or subtle data corruption.

### Pitfall 1: Index Ordering Breaks CI Silently

**What goes wrong:** New entries added to the `index` file in the wrong position cause `test_index_order.py` to fail. The ordering rules are non-obvious: entries are grouped by OS alphabetically, then sorted by **descending command length** within each OS group. Within same-length commands, alphabetical order applies. Getting this wrong is the most common CI failure when adding templates.

**Why it happens:** The ordering algorithm in `check_order()` uses command string length (after stripping the OS prefix) as the primary sort key within an OS group, not alphabetical order of the command itself. Developers expect alphabetical ordering and insert entries accordingly.

**Consequences:** CI fails on `test_index_ordering()`. The error message ("Current Command len larger than previous") can be confusing. Developers may thrash trying different positions.

**Prevention:**
- Before inserting a new ASA entry, measure the command portion length (everything after `cisco_asa_` in the template filename, minus `.textfsm`). For example, `show_resource_usage` = 20 chars.
- Find the existing ASA entry block (lines 210-250 in the current index) and insert at the correct position: longest commands first, alphabetically within same-length groups.
- Run `pytest tests/test_index_order.py -x` immediately after editing the index.

**Detection:** Run `pytest tests/test_index_order.py` before running the full test suite. Catches ordering issues in seconds.

**Phase relevance:** Every phase that adds a new template must handle this. Establish the pattern in Phase 1.

---

### Pitfall 2: Pipe-Filtered Commands Have No ntc-templates Precedent

**What goes wrong:** The project needs templates for commands like `show traffic | i 1 minute|Data|side` and `show resource usage detail | i Resource|memory`. The ntc-templates index uses regex patterns for command matching, and the pipe character (`|`) in a command string conflicts with regex special characters. There is no existing pattern in the 966-template index for pipe-filtered commands. The test framework derives the command from the directory name (`tests/cisco_asa/{command}/`) by replacing underscores with spaces, which means the pipe and its arguments must be encodable in a directory name.

**Why it happens:** ntc-templates was designed for full commands, not filtered output. ASA operators commonly use `| include` (abbreviated `| i`) to filter verbose output to only the lines they need. The `get-asa-stats` project sends these filtered commands directly.

**Consequences:** If the index regex or directory naming is wrong, the template lookup via `parse_output()` fails silently (returns empty list) or matches the wrong template. The test harness cannot reconstruct the correct command from the directory path.

**Prevention:**
- Decide on a naming convention before writing the first pipe-filtered template. Options:
  1. Match the filtered output with the base command's template (e.g., `show resource usage detail` template handles both filtered and unfiltered output). This avoids the pipe problem entirely but means the template must parse a subset of lines.
  2. Create a separate template with a pipe-encoding convention in the filename/directory (e.g., `show_resource_usage_detail_pipe_i_Resource_memory`). This requires a regex in the index that matches the literal pipe command.
- Test the index regex match by calling `parse_output(platform="cisco_asa", command="show traffic | i drop", data=raw)` directly in a Python REPL before committing.
- The `clitable` library performs regex matching on the command string. The pipe character in the command must either be escaped in the regex (`\|`) or the regex must use a pattern that absorbs it (e.g., `sh[[ow]] traffic.*`).

**Detection:** If `parse_output()` returns `[]` for a valid raw output, the template lookup failed -- check the index regex.

**Phase relevance:** Must be resolved in Phase 1 before any pipe-filtered template work begins. This is an architectural decision that affects naming of all subsequent filtered-command templates.

---

### Pitfall 3: ASA `show asp drop` Output Varies Wildly Across Versions

**What goes wrong:** The existing upstream `show_asp_drop.textfsm` template hardcodes ~117 specific drop reason names as individual Value fields (e.g., `ACL_DROP`, `BAD_TCP_CKSUM`, `TCP_3WHS_FAILED`). Any ASA version that introduces new drop reasons or changes the description text will produce unmatched lines that hit the `Error "LINE NOT FOUND"` catch-all and fail parsing entirely.

**Why it happens:** The template design uses one Value per drop reason rather than a repeating record pattern with generic `REASON` and `COUNT` fields. The upstream template was written for a specific ASA version's drop list.

**Consequences:** The `-> Error "LINE NOT FOUND"` rule causes the entire parse to abort on the first unrecognized line. The replacement template for your ASA 9.8(4) must handle its specific output, but the mock data shows a different format than what the upstream template expects (e.g., "Flow drop: Dest route lookup failed" vs. the upstream template's expected format).

**Prevention:**
- Compare the mock `show asp drop` output from `mock_device_responses.yaml` against the upstream template line-by-line before deciding to reuse or rewrite.
- Consider a record-based design: `Value REASON (.+?)`, `Value COUNT (\d+)`, `Value SECTION (.+)` with a `Record` action per line. This is more resilient to version differences.
- If keeping the hardcoded approach, add a permissive catch-all for unrecognized lines (skip them rather than error).

**Detection:** Run the template against the mock data. If it returns an empty list or raises a `ParsingException`, the template has unmatched lines.

**Phase relevance:** Directly relevant when building the `show asp drop` replacement template.

---

### Pitfall 4: YAML Test Fixtures -- All Values Must Be Strings

**What goes wrong:** YAML test fixture files (`.yml`) contain all values as quoted strings, even numbers. Writing `current: 0` instead of `current: "0"` causes the test comparison to fail because TextFSM always returns string values. The test framework compares parsed output (strings) against reference data (YAML-loaded values), and YAML auto-types unquoted numbers as integers.

**Why it happens:** YAML specification interprets `0` as integer, `"0"` as string. TextFSM captures are always strings. The test uses `==` comparison, so `"0" != 0`.

**Consequences:** `correct_data_in_entries_test()` fails with unhelpful messages like `entry #0, key: current` without showing the type mismatch. Debugging requires inspecting both values' types manually.

**Prevention:**
- Always quote all values in `.yml` fixture files, including numbers, empty strings, and values that look like booleans.
- Use the existing YAML fixtures as reference: every value in `cisco_asa_show_resource_usage.yml` is quoted.
- Run `python -c "import yaml; print(type(yaml.safe_load('current: 0')['current']))"` to verify -- it returns `<class 'int'>`.

**Detection:** Test failures in `correct_data_in_entries_test` where the key exists but the value doesn't match. Add `repr()` to debug output to see type differences.

**Phase relevance:** Applies to every phase -- every template needs fixture files.

---

### Pitfall 5: Replacing Upstream Templates Breaks Existing Test Fixtures

**What goes wrong:** When replacing an existing template (e.g., `show_version`, `show_interface`, `show_asp_drop`), the new template may not parse the existing upstream test fixture `.raw` files correctly. The test framework runs ALL `.raw` files in the test directory against the template, so both old and new fixtures must parse correctly, or old fixtures must be removed.

**Why it happens:** Existing upstream fixtures represent diverse ASA models, software versions, and output variations (e.g., 10 different `show_interface` raw files covering port-channels, tunnels, VLANs, 10GigE). A replacement template tuned for ASA 9.8(4) may not handle all these variations.

**Consequences:** `test_raw_data_against_mock` fails for the old fixtures. If you delete old fixtures, you lose coverage for edge cases. If you keep them, your template must handle all variations.

**Prevention:**
- Before modifying a template, catalog all existing `.raw` files for that command. For `show_interface`, there are 10 raw files covering many interface types.
- Decision: either (a) make the replacement template backward-compatible with all existing fixtures, or (b) archive old fixtures and accept reduced coverage.
- Test incrementally: `pytest tests/cisco_asa/show_interface/ -x` to run only that command's tests.

**Detection:** Run the command-specific test directory before running the full suite.

**Phase relevance:** Applies to Phase 1 and every phase that replaces an existing upstream template (`show_version`, `show_interface`, `show_asp_drop`, `show_resource_usage`).

## Moderate Pitfalls

### Pitfall 6: TextFSM `Record` vs Single-Record Templates

**What goes wrong:** Templates for commands that produce a single block of output (like `show version`, `show cpu`, `show memory`) should NOT use `Record` actions. TextFSM accumulates values into a single row and emits it at EOF. If `Record` is placed incorrectly, you get multiple partial records or an empty final record.

**Why it happens:** Developers familiar with multi-record templates (like `show interface` which emits one record per interface) apply the same `Record` pattern to single-output commands.

**Prevention:**
- For single-output commands (`show version`, `show cpu`, `show memory`, `show clock`, `show conn count`): let TextFSM emit one record at EOF. Do not use `Record` in rules.
- For multi-record commands (`show interface`, `show resource usage`, `show asp drop` if record-based): use `-> Continue.Record` or `-> Record` at the start of each new block.
- The existing `show_version.textfsm` is a good example of a single-record template -- no `Record` actions anywhere.

**Detection:** Parsed output has more entries than expected, or the last entry has mostly empty values.

### Pitfall 7: TextFSM `Continue` Misuse Causes Double-Matching

**What goes wrong:** The `Continue` action tells TextFSM to keep trying rules on the same line. Using `Continue` on a rule that captures a value, followed by another rule that also captures on the same line, works correctly. But using `Continue` on a rule that transitions to a new state (e.g., `-> Continue.Record`) and then having subsequent rules in the NEW state also match the same line does NOT work -- the state transition happens but the line is consumed.

**Why it happens:** `Continue` re-applies rules within the SAME state. It does not replay the line in the new state after a state transition.

**Prevention:**
- Use `Continue` only for multi-capture on a single line within the same state.
- The existing `show_interface.textfsm` uses `-> Continue.Record` correctly: it records the previous interface's data when it sees a new `Interface` line, then captures the new interface's values on the same line.
- Test with output containing at least 2 records to verify boundaries are correct.

**Detection:** First record has correct data but subsequent records are missing values, or values bleed between records.

### Pitfall 8: Capture Group Name Must Match YAML Key Exactly (Case-Insensitive Mapping)

**What goes wrong:** TextFSM Value names are UPPERCASE (enforced by `test_capture_group.py`), but the YAML fixture keys must be lowercase versions of the same names. The `parse_output()` function returns lowercase keys. Writing `INTERFACE` in the template but `Interface` or `INTERFACE` in the YAML fixture causes mismatches.

**Why it happens:** TextFSM internally lowercases the header names when producing output. The test framework compares keys from `parse_output()` (lowercase) against YAML keys.

**Prevention:**
- Template Value: `INTERFACE` -> YAML key: `interface`
- Template Value: `ONEMIN_IN_PPS` -> YAML key: `onemin_in_pps`
- Always lowercase with underscores in YAML fixtures.

**Detection:** `all_entries_have_the_same_keys_test` fails showing key differences.

### Pitfall 9: Empty Values in Fixtures Must Be Empty Strings

**What goes wrong:** When a TextFSM Value is defined but not matched for a given record, it returns an empty string `""`. The YAML fixture must use `""` (quoted empty string), not `~` (null), not omitting the key entirely, and not `''` (which is also fine but inconsistent with convention).

**Why it happens:** YAML treats `~` as null, and omitted keys produce `KeyError` in tests.

**Prevention:**
- Every key defined as a Value in the template must appear in every record in the YAML fixture.
- Unmatched values should be `""` in the fixture. See the `show_asp_drop` fixture: many counters have `""` for drop types not present in the output.

**Detection:** `all_entries_have_the_same_keys_test` catches missing keys. `correct_data_in_entries_test` catches null vs. empty string mismatches.

### Pitfall 10: Index Regex Must Support Command Abbreviations

**What goes wrong:** The ntc-templates index uses a specific abbreviation syntax: `sh[[ow]] ver[[sion]]` means the command can be abbreviated as `sh ver`, `show ver`, `sh version`, `show version`, etc. Writing a plain regex like `show version` will only match the full command, breaking users who pass abbreviated commands to `parse_output()`.

**Why it happens:** The double-bracket syntax is unfamiliar. It looks optional but is actually required for user-facing templates.

**Prevention:**
- Follow the existing pattern exactly. Study how existing ASA entries use `sh[[ow]]` not `show`.
- For new commands: `show clock` -> `sh[[ow]] cl[[ock]]`, `show conn count` -> `sh[[ow]] co[[nn]] c[[ount]]`.
- The abbreviation must match what the ASA CLI accepts. ASA requires enough characters to be unambiguous.

**Detection:** `parse_output()` works with full command strings but fails with abbreviated ones.

## Minor Pitfalls

### Pitfall 11: `Error` Catch-All Rule Behavior

**What goes wrong:** Many existing templates end states with `^. -> Error` or `^.* -> Error "LINE NOT FOUND"`. This causes the parser to ABORT on any unrecognized line. During development, this is useful for catching incomplete templates. In production, it means a single unexpected line (firmware-version-specific banner, warning message, trailing whitespace) kills the entire parse.

**Prevention:**
- During development: use `-> Error` catch-alls to find lines your template misses.
- Before finalizing: consider whether unrecognized lines should be skipped (remove the Error rule) or fail (keep it). For health/performance monitoring data, failing is usually better than silently dropping data.
- Add blank line handling (`^\s*$$`) before the Error catch-all.

**Detection:** `ParsingException` or empty results when parsing real device output that has minor differences from test fixtures.

### Pitfall 12: Test Directory Naming Derives Command from Underscores

**What goes wrong:** The test framework reconstructs the command by splitting the directory path and replacing underscores with spaces: `tests/cisco_asa/show_resource_usage/` becomes command `show resource usage`. If your command contains hyphens (like `show access-list`), the directory must use the hyphen literally: `show_access-list`. Getting this wrong means the test harness passes the wrong command to `parse_output()`, and template lookup fails.

**Why it happens:** The `raw_template_test()` function in the test framework does `command = " ".join(parts[2].split("_"))` on the directory name.

**Prevention:**
- Directory name = template filename without the platform prefix and `.textfsm` extension.
- `cisco_asa_show_asp_drop.textfsm` -> directory: `tests/cisco_asa/show_asp_drop/`
- `cisco_asa_show_access-list.textfsm` -> directory: `tests/cisco_asa/show_access-list/`
- Keep hyphens as hyphens, only spaces become underscores.

**Detection:** Tests fail with empty parsed output even though the template works manually.

### Pitfall 13: `List` Value Type Serialization in YAML

**What goes wrong:** TextFSM `List` type Values (like `INTERFACES` and `SERIAL` in the existing `show_version.textfsm`) produce Python lists. The YAML fixture must represent these as YAML lists, not comma-separated strings.

**Prevention:**
- Template: `Value List INTERFACES (\S+)` -> YAML: `interfaces: ["GigabitEthernet0/0", "GigabitEthernet0/1"]`
- If using `List` type, verify the fixture uses YAML list syntax.
- Most health/monitoring templates likely won't need `List` values, but `show version` (being replaced) uses them for interfaces and serial numbers.

**Detection:** Type mismatch in test comparison -- string vs list.

## Phase-Specific Warnings

| Phase Topic | Likely Pitfall | Mitigation |
|-------------|---------------|------------|
| First template (show clock or similar simple command) | Index ordering (#1), YAML quoting (#4), directory naming (#12) | Use as pattern-setter; validate all conventions before moving on |
| Pipe-filtered commands (show traffic \| i, show resource usage detail \| i) | No precedent for pipe in index (#2) | Resolve naming/regex convention first as architectural decision |
| Replacing show_version | Breaking 4 existing test fixtures (#5), List value serialization (#13) | Test against all existing .raw files before and after |
| Replacing show_interface | Breaking 10 existing test fixtures (#5), Continue/Record boundaries (#6, #7) | Most complex template; has many interface type variations |
| Replacing show_asp_drop | Version-dependent drop reasons (#3), Error catch-all behavior (#11) | Consider record-based design over hardcoded drop names |
| Replacing show_resource_usage | Template already works well for tabular data | Verify mock output matches existing template's expected format |
| New commands (show cpu, show memory, show conn count) | Single-record template design (#6) | Simpler templates; good candidates for early phases |

## Sources

- Codebase analysis: `tests/test_index_order.py` (index ordering rules, lines 79-126)
- Codebase analysis: `tests/test_capture_group.py` (naming enforcement)
- Codebase analysis: `tests/test_testcases_exists.py` (fixture requirements)
- Codebase analysis: `tests/test_structured_data_against_parsed_reference_files.py` (comparison logic)
- Codebase analysis: `tests/__init__.py` (index loading, command derivation from paths)
- Codebase analysis: existing ASA templates (`show_asp_drop`, `show_version`, `show_interface`, `show_resource_usage`)
- Codebase analysis: `ntc_templates/templates/index` (ASA entries, lines 210-250)
- Project context: `mock_device_responses.yaml` (pipe-filtered commands: `show traffic | i`, `show resource usage detail | i`)
- Project context: `.planning/PROJECT.md`, `.planning/codebase/CONCERNS.md`, `.planning/codebase/TESTING.md`

---

*Pitfalls analysis: 2026-03-17*
