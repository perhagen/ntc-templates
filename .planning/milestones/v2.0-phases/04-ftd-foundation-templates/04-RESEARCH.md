# Phase 4: FTD Foundation Templates - Research

**Researched:** 2026-03-18
**Domain:** TextFSM templates for Cisco FTD cluster commands
**Confidence:** HIGH

## Summary

Phase 4 delivers five cisco_ftd TextFSM templates that establish the cluster-aware parsing patterns used by all subsequent FTD phases. The five commands span three distinct structural patterns: no-cluster (show time), bracket headers (show version), summary+per-node blocks (show cluster cpu usage, show cluster memory), and standard cluster headers (show crypto accelerator usage). All source data comes from a 3-node FP3140 cluster running FTD v7.2.3.

The existing project infrastructure (cisco_ftd platform registration, tests/cisco_ftd/ directory, three-artifact contract) is already in place from upstream templates. The v1.0 ASA templates provide direct regex pattern precedents for cpu and memory parsing. The primary new pattern is `Value Filldown NODE` for cluster-aware multi-block output.

**Primary recommendation:** Implement templates in order of increasing cluster complexity: show_time (no cluster) -> show_version (bracket header, 1 node) -> show_crypto_accelerator_usage (standard header, 3 nodes) -> show_cluster_cpu_usage (summary + 3 nodes) -> show_cluster_memory (summary + 3 nodes). This introduces one new pattern at a time.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- Standard cluster header regex: `^\s*(\S+?)(?:\(LOCAL\))?:\*{5,}` -- captures node name, strips (LOCAL) suffix
- Bracket header (show version): `^-{5,}\[\s*(\S+)\s*\]-{5,}` -- captures node name from bracket format
- Summary block header: `Usage Summary In Cluster:\*+` -- skip or capture as pseudo-node "Cluster"
- All cluster-aware templates use `Value Filldown NODE`
- Drop "cluster exec" from template names -- it's a transport prefix, not command identity
- Template files: `cisco_ftd_show_{command}.textfsm` with underscores replacing spaces
- Index regex handles optional `cluster exec` prefix via `(?:cl[[uster]]\s+e[[xec]]\s+)?`
- All test fixtures derived from ftd_device_responses.yaml at `/Users/phagen/src/get-asa-stats/ftd_device_responses.yaml`
- Platform: FP3140, 3-node cluster, FTD v7.2.3
- Node names: fp3140-1 (LOCAL/control), fp3140-2, fp3140-3

### Claude's Discretion
- Exact Value field names and regex patterns (following ntc-templates conventions)
- Whether summary blocks produce records or are skipped
- Number and grouping of plans within this phase
- Index abbreviation syntax choices

### Deferred Ideas (OUT OF SCOPE)
None -- discussion stayed within phase scope
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| FTD-01 | TextFSM template for `show time` capturing UTC, LOCALTIME | Single-record, no cluster. Exact output analyzed below. |
| FTD-02 | TextFSM template for `show version` with NODE, MODEL, UUID, LSP_VERSION, VDB_VERSION (bracket header) | Bracket header format analyzed. Only 1 node in source data. |
| FTD-03 | TextFSM template for `show cluster cpu usage` with NODE, CPU_5SEC, CPU_1MIN, CPU_5MIN | Summary + 3 per-node blocks analyzed. Reuses ASA show_cpu regex. |
| FTD-04 | TextFSM template for `show cluster memory` with NODE, FREE_MEMORY, FREE_PERCENT, USED_MEMORY, USED_PERCENT, TOTAL_MEMORY | Summary + 3 per-node blocks analyzed. Reuses ASA show_memory regex. |
| FTD-05 | TextFSM template for `show crypto accelerator usage` with NODE, IPSEC_SSL_CORES, IPSEC_SSL_UTILIZATION, ASYMMETRIC_CORES, ASYMMETRIC_UTILIZATION | Standard cluster header, 2 data lines per node. |
| FTD-INFR-01 | All 19 FTD templates registered in index with correct ordering | Phase 4 adds 5 entries; ordering analysis provided below. |
| FTD-INFR-02 | Test fixture pair (.raw + .yml) for each template | Fixture data extracted from ftd_device_responses.yaml. |
| FTD-INFR-03 | All YAML fixture values quoted as strings | Convention verified from v1.0 examples. |
| FTD-INFR-04 | All FTD templates pass `pytest tests/` | Test framework auto-discovers new templates. |
| FTD-INFR-05 | Cluster-aware templates include NODE field | 4 of 5 templates are cluster-aware (show_time excluded). |
</phase_requirements>

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| textfsm | (project dependency) | Template parsing engine | Core of ntc-templates |
| pytest | 9.0.2 | Test framework | Project standard, auto-discovers fixtures |
| Python | 3.14.3 | Runtime | Project .venv |

### Supporting
No additional libraries needed. All work uses existing project infrastructure.

**Installation:** No new packages required. Use existing `.venv`.

## Architecture Patterns

### Recommended Project Structure
```
ntc_templates/templates/
  cisco_ftd_show_time.textfsm
  cisco_ftd_show_version.textfsm
  cisco_ftd_show_cluster_cpu_usage.textfsm
  cisco_ftd_show_cluster_memory.textfsm
  cisco_ftd_show_crypto_accelerator_usage.textfsm
  index                                        # 5 new entries added

tests/cisco_ftd/
  show_time/
    cisco_ftd_show_time.raw
    cisco_ftd_show_time.yml
  show_version/
    cisco_ftd_show_version.raw
    cisco_ftd_show_version.yml
  show_cluster_cpu_usage/
    cisco_ftd_show_cluster_cpu_usage.raw
    cisco_ftd_show_cluster_cpu_usage.yml
  show_cluster_memory/
    cisco_ftd_show_cluster_memory.raw
    cisco_ftd_show_cluster_memory.yml
  show_crypto_accelerator_usage/
    cisco_ftd_show_crypto_accelerator_usage.raw
    cisco_ftd_show_crypto_accelerator_usage.yml
```

### Pattern 1: Single-Record No-Cluster (show_time)
**What:** Simple template with no cluster awareness, produces 1 record.
**When to use:** Commands that don't have cluster exec output.

Source output:
```
UTC -       Wed May 31 21:01:19 UTC 2023
Localtime - Wed May 31 17:01:20 EDT 2023
```

Template design:
```
Value UTC (.+)
Value LOCALTIME (.+)

Start
  ^UTC\s+-\s+${UTC}
  ^Localtime\s+-\s+${LOCALTIME}
  ^\s*$$
  ^. -> Error
```

Expected records: 1
```yaml
- utc: "Wed May 31 21:01:19 UTC 2023"
  localtime: "Wed May 31 17:01:20 EDT 2023"
```

### Pattern 2: Bracket Header Cluster (show_version)
**What:** Template using bracket-format headers `----[ node ]----` with key-value pairs.
**When to use:** Commands with bracket-delimited node sections.

Source output (only 1 node in source data):
```
--------------------[ fp3140-1 ]--------------------
Model                     : Cisco Secure Firewall 3140 Threat Defense (80) Version 7.2.3 (Build 77)
UUID                      : d57df0aa-fc43-11ed-b514-efbf30c6a94c
LSP version               : lsp-rel-20230530-2006
VDB version               : 353
----------------------------------------------------
```

Template design:
```
Value Filldown NODE (\S+)
Value Required MODEL (.+)
Value UUID (\S+)
Value LSP_VERSION (\S+)
Value VDB_VERSION (\S+)

Start
  ^-+\[\s*${NODE}\s*\]-+ -> Continue
  ^Model\s+:\s+${MODEL}
  ^UUID\s+:\s+${UUID}
  ^LSP\s+version\s+:\s+${LSP_VERSION}
  ^VDB\s+version\s+:\s+${VDB_VERSION} -> Record
  ^-+\s*$$
  ^\s*$$
  ^. -> Error
```

Note: The closing `----` line (no brackets) must not trigger NODE match. The bracket regex `^-+\[\s*(\S+)\s*\]-+` correctly excludes plain dashes.

Expected records: 1 (only 1 node in source data)
```yaml
- node: "fp3140-1"
  model: "Cisco Secure Firewall 3140 Threat Defense (80) Version 7.2.3 (Build 77)"
  uuid: "d57df0aa-fc43-11ed-b514-efbf30c6a94c"
  lsp_version: "lsp-rel-20230530-2006"
  vdb_version: "353"
```

### Pattern 3: Standard Cluster Header (show_crypto_accelerator_usage)
**What:** Template using `node:****` headers with simple data lines per node.
**When to use:** Commands with standard cluster exec output format.

Source output:
```
fp3140-1(LOCAL):******************************************************
64 IPSec/SSL crypto cores, utilization 18.8%
80 Asymmetric crypto cores, utilization 3.8%


fp3140-2:*************************************************************
64 IPSec/SSL crypto cores, utilization 12.2%
80 Asymmetric crypto cores, utilization 2.5%


fp3140-3:*************************************************************
64 IPSec/SSL crypto cores, utilization 8.8%
80 Asymmetric crypto cores, utilization 2.5%
```

Template design:
```
Value Filldown NODE (\S+)
Value Required IPSEC_SSL_CORES (\d+)
Value IPSEC_SSL_UTILIZATION ([\d.]+)
Value ASYMMETRIC_CORES (\d+)
Value ASYMMETRIC_UTILIZATION ([\d.]+)

Start
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,} -> Continue
  ^${IPSEC_SSL_CORES}\s+IPSec/SSL\s+crypto\s+cores,\s+utilization\s+${IPSEC_SSL_UTILIZATION}%
  ^${ASYMMETRIC_CORES}\s+Asymmetric\s+crypto\s+cores,\s+utilization\s+${ASYMMETRIC_UTILIZATION}% -> Record
  ^\s*$$
  ^. -> Error
```

Expected records: 3
```yaml
- node: "fp3140-1"
  ipsec_ssl_cores: "64"
  ipsec_ssl_utilization: "18.8"
  asymmetric_cores: "80"
  asymmetric_utilization: "3.8"
- node: "fp3140-2"
  ipsec_ssl_cores: "64"
  ipsec_ssl_utilization: "12.2"
  asymmetric_cores: "80"
  asymmetric_utilization: "2.5"
- node: "fp3140-3"
  ipsec_ssl_cores: "64"
  ipsec_ssl_utilization: "8.8"
  asymmetric_cores: "80"
  asymmetric_utilization: "2.5"
```

### Pattern 4: Summary + Per-Node (show_cluster_cpu_usage)
**What:** Template with a "Usage Summary In Cluster" block followed by per-node blocks.
**When to use:** Cluster commands that aggregate across all nodes.

Source output:
```
Usage Summary In Cluster:*********************************************
CPU Utilization for 5 seconds = 22%; 1 minute: 3% 5 minutes: 1%


fp3140-1(LOCAL):******************************************************
CPU Utilization for 5 seconds = 19%; 1 minute: 2% 5 minutes: 1%


fp3140-2:*************************************************************
CPU Utilization for 5 seconds = 19%; 1 minute: 2% 5 minutes: 1%


fp3140-3:*************************************************************
CPU Utilization for 5 seconds = 27%; 1 minute: 4% 5 minutes: 1%
```

**Recommendation on summary blocks:** Include the summary as a record with NODE="Cluster". This gives consumers the cluster-wide aggregate alongside per-node data, and "Cluster" clearly distinguishes it from real node names. The summary line `Usage Summary In Cluster:***` conveniently matches the standard cluster header regex if we handle the "Usage Summary In " prefix -- but it is simpler to use a dedicated match rule that sets NODE to "Cluster".

Template design:
```
Value Filldown NODE (\S+)
Value Required CPU_5SEC (\d+)
Value CPU_1MIN (\d+)
Value CPU_5MIN (\d+)

Start
  ^Usage\s+Summary\s+In\s+Cluster -> Continue.Record
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,} -> Continue.Record
  ^CPU\s+[Uu]tilization\s+for\s+5\s+seconds\s+=\s+${CPU_5SEC}%;\s+1\s+minute:\s+${CPU_1MIN}%\s+5\s+minutes:\s+${CPU_5MIN}%
  ^\s*$$
  ^. -> Error
```

Wait -- the `Continue.Record` approach has a problem. `Continue.Record` would record the *previous* record and continue processing the current line. The first header has no previous data. Let me reconsider.

Better approach: Use standard Record action on the data line, with a dedicated rule for the summary header that sets NODE to "Cluster".

```
Value Filldown NODE (\S+)
Value Required CPU_5SEC (\d+)
Value CPU_1MIN (\d+)
Value CPU_5MIN (\d+)

Start
  ^Usage\s+Summary\s+In\s+Cluster -> Continue
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,} -> Continue
  ^CPU\s+[Uu]tilization\s+for\s+5\s+seconds\s+=\s+${CPU_5SEC}%;\s+1\s+minute:\s+${CPU_1MIN}%\s+5\s+minutes:\s+${CPU_5MIN}% -> Record
  ^\s*$$
  ^. -> Error
```

Issue: "Usage Summary In Cluster" does not match `(\S+)` for NODE because it has spaces. We need a separate rule:

```
Value Filldown NODE (\S+)
Value Required CPU_5SEC (\d+)
Value CPU_1MIN (\d+)
Value CPU_5MIN (\d+)

Start
  ^Usage\s+Summary\s+In\s+Cluster -> Continue
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,} -> Continue
  ^CPU\s+[Uu]tilization\s+for\s+5\s+seconds\s+=\s+${CPU_5SEC}%;\s+1\s+minute:\s+${CPU_1MIN}%\s+5\s+minutes:\s+${CPU_5MIN}% -> Record
  ^\s*$$
  ^. -> Error
```

The summary header line `Usage Summary In Cluster:***` will first match the "Usage Summary" rule (which does nothing since NODE regex `\S+` can't match), then fall through to the second rule where `\S+` tries to match "Usage" -- but the full pattern `^\s*${NODE}(?:\(LOCAL\))?:\*{5,}` won't match "Usage Summary In Cluster:***" because "Usage" followed by " Summary..." doesn't match `(\S+?)(?:\(LOCAL\))?:\*{5,}`. Actually it could: `\S+?` is non-greedy and would match "Usage", then `(?:\(LOCAL\))?` is optional, then needs `:` -- but "Usage" is followed by space, not `:`. So the second rule won't match the summary line. Good.

**Problem:** NODE will be empty/unset for the summary record. We need NODE to be "Cluster" for the summary block. The Filldown NODE with `(\S+)` can't capture from the summary header because the word before `:` is "Cluster" in "In Cluster:***" but the full line doesn't match the regex pattern.

**Solution:** Expand NODE regex to also match "Cluster" from summary lines. Use two header rules:

```
Value Filldown NODE (\S+)
Value Required CPU_5SEC (\d+)
Value CPU_1MIN (\d+)
Value CPU_5MIN (\d+)

Start
  ^Usage\s+Summary\s+In\s+${NODE}:\*+ -> Continue
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,} -> Continue
  ^CPU\s+[Uu]tilization\s+for\s+5\s+seconds\s+=\s+${CPU_5SEC}%;\s+1\s+minute:\s+${CPU_1MIN}%\s+5\s+minutes:\s+${CPU_5MIN}% -> Record
  ^\s*$$
  ^. -> Error
```

This captures "Cluster" as NODE from the summary line. Then per-node headers overwrite it with "fp3140-1" etc. Clean and elegant.

Expected records: 4 (1 summary "Cluster" + 3 per-node)
```yaml
- node: "Cluster"
  cpu_5sec: "22"
  cpu_1min: "3"
  cpu_5min: "1"
- node: "fp3140-1"
  cpu_5sec: "19"
  cpu_1min: "2"
  cpu_5min: "1"
- node: "fp3140-2"
  cpu_5sec: "19"
  cpu_1min: "2"
  cpu_5min: "1"
- node: "fp3140-3"
  cpu_5sec: "27"
  cpu_1min: "4"
  cpu_5min: "1"
```

### Pattern 5: Summary + Per-Node Memory (show_cluster_memory)
**What:** Same summary+per-node pattern as CPU, but with memory fields.

Source output:
```
Usage Summary In Cluster:*********************************************
Free memory:      174136796743 bytes (77%)
Used memory:      51502545008 bytes (23%)
-------------     ----------------
Total memory:     225639341751 bytes (100%)


fp3140-1(LOCAL):******************************************************
Free memory:      58051649405 bytes (77%)
Used memory:      17161464512 bytes (23%)
-------------     ----------------
Total memory:     75213113917 bytes (100%)


fp3140-2:*************************************************************
Free memory:      58016548253 bytes (77%)
Used memory:      17196565664 bytes (23%)
-------------     ----------------
Total memory:     75213113917 bytes (100%)


fp3140-3:*************************************************************
Free memory:      58068599085 bytes (77%)
Used memory:      17144514832 bytes (23%)
-------------     ----------------
Total memory:     75213113917 bytes (100%)
```

Template design:
```
Value Filldown NODE (\S+)
Value Required FREE_MEMORY (\d+)
Value FREE_PERCENT (\d+)
Value USED_MEMORY (\d+)
Value USED_PERCENT (\d+)
Value TOTAL_MEMORY (\d+)

Start
  ^Usage\s+Summary\s+In\s+${NODE}:\*+ -> Continue
  ^\s*${NODE}(?:\(LOCAL\))?:\*{5,} -> Continue
  ^Free\s+memory:\s+${FREE_MEMORY}\s+bytes\s+\(${FREE_PERCENT}%\)
  ^Used\s+memory:\s+${USED_MEMORY}\s+bytes\s+\(${USED_PERCENT}%\)
  ^Total\s+memory:\s+${TOTAL_MEMORY}\s+bytes -> Record
  ^-+\s+-+
  ^\s*$$
  ^. -> Error
```

Expected records: 4 (1 summary "Cluster" + 3 per-node)
```yaml
- node: "Cluster"
  free_memory: "174136796743"
  free_percent: "77"
  used_memory: "51502545008"
  used_percent: "23"
  total_memory: "225639341751"
- node: "fp3140-1"
  free_memory: "58051649405"
  free_percent: "77"
  used_memory: "17161464512"
  used_percent: "23"
  total_memory: "75213113917"
- node: "fp3140-2"
  free_memory: "58016548253"
  free_percent: "77"
  used_memory: "17196565664"
  used_percent: "23"
  total_memory: "75213113917"
- node: "fp3140-3"
  free_memory: "58068599085"
  free_percent: "77"
  used_memory: "17144514832"
  used_percent: "23"
  total_memory: "75213113917"
```

### Anti-Patterns to Avoid
- **Hardcoding node names in regex:** Never use `fp3140` in patterns. Use generic `\S+`.
- **Omitting `^. -> Error`:** All templates MUST end with this catch-all to fail loudly on unexpected input.
- **Using `Value Required NODE`:** NODE must be Filldown, not Required. It's set once per block, not per line.
- **Numeric YAML values:** Always quote: `"77"` not `77`.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| YAML fixture generation | Manual typing | Copy from ftd_device_responses.yaml, format per convention | Typos in fixture values break tests silently |
| Index ordering | Guessing position | Count filename lengths, insert longest first | CI enforces `test_index_order.py` |
| Cluster header parsing | Custom per-template regex | Standard patterns from CONTEXT.md decisions | Consistency across all 19 FTD templates |

## Common Pitfalls

### Pitfall 1: Summary Header Matching Standard Cluster Regex
**What goes wrong:** `Usage Summary In Cluster:***` ends with `:\*+` like node headers, potentially matching the standard cluster regex and producing corrupt NODE values.
**Why it happens:** Both patterns end with `colon + asterisks`.
**How to avoid:** Place the summary-specific rule BEFORE the standard cluster header rule. The summary rule captures "Cluster" as NODE. The standard rule only fires on actual node lines.
**Warning signs:** NODE value of "Usage" or empty NODE in summary records.

### Pitfall 2: show_version Closing Dashes Match Node Header
**What goes wrong:** The closing `----------------------------------------------------` line (no brackets) could match a poorly written header regex.
**Why it happens:** Line is all dashes with no brackets.
**How to avoid:** Bracket header regex `^-+\[\s*(\S+)\s*\]-+` requires brackets, so plain dashes don't match. Match closing dashes with `^-+\s*$$` rule.
**Warning signs:** Extra empty records or Error state triggers.

### Pitfall 3: Filldown NODE Persists Across Blocks
**What goes wrong:** If a node header regex fails to fire, all subsequent records inherit the previous node's name.
**Why it happens:** `Value Filldown` retains its value until explicitly overwritten.
**How to avoid:** Test with full multi-node output. Verify each record has the correct NODE value in the fixture.
**Warning signs:** All records showing the same NODE value.

### Pitfall 4: Index Entry Ordering for Phase 4 Templates
**What goes wrong:** `test_index_order.py` fails if entries aren't ordered by descending filename length within the cisco_ftd group.
**Why it happens:** CI enforces longest-first ordering.
**How to avoid:** Pre-calculate all 5 entry filenames and sort. See index ordering section below.
**Warning signs:** `pytest tests/test_index_order.py` fails.

### Pitfall 5: (LOCAL) Suffix in NODE
**What goes wrong:** NODE captures "fp3140-1(LOCAL)" instead of "fp3140-1".
**Why it happens:** Without `(?:\(LOCAL\))?` in the regex, `\S+` matches the entire string including "(LOCAL)".
**How to avoid:** Use the locked regex `(\S+?)(?:\(LOCAL\))?:\*{5,}` with non-greedy `\S+?`.
**Warning signs:** Fixture NODE value includes "(LOCAL)".

## Code Examples

### Index Entries for Phase 4

Filename length ordering (longest first):
1. `cisco_ftd_show_crypto_accelerator_usage.textfsm` (50 chars)
2. `cisco_ftd_show_cluster_cpu_usage.textfsm` (42 chars)
3. `cisco_ftd_show_cluster_memory.textfsm` (39 chars)
4. `cisco_ftd_show_version.textfsm` (32 chars)
5. `cisco_ftd_show_time.textfsm` (29 chars)

These must be inserted BEFORE the existing `cisco_ftd_show_vpn-sessiondb_anyconnect.textfsm` (52 chars) entry only if they are shorter. Since `vpn-sessiondb_anyconnect` at 52 chars is longer than all 5 new entries, it stays first.

Updated cisco_ftd index block:
```
cisco_ftd_show_vpn-sessiondb_anyconnect.textfsm, .*, cisco_ftd, sh[[ow]] vpn-[[sessiondb]] a[[nyconnect]]
cisco_ftd_show_crypto_accelerator_usage.textfsm, .*, cisco_ftd, sh[[ow]] cry[[pto]] ac[[celerator]] u[[sage]]
cisco_ftd_show_cluster_cpu_usage.textfsm, .*, cisco_ftd, sh[[ow]] cl[[uster]] cp[[u]] u[[sage]]
cisco_ftd_show_cluster_memory.textfsm, .*, cisco_ftd, sh[[ow]] cl[[uster]] me[[mory]]
cisco_ftd_show_version.textfsm, .*, cisco_ftd, sh[[ow]] ver[[sion]]
cisco_ftd_show_time.textfsm, .*, cisco_ftd, sh[[ow]] ti[[me]]
```

Note: The `cluster exec` prefix is NOT needed in the index regex for these commands because:
- `show cluster cpu usage` and `show cluster memory` already start with "show" (not "cluster exec")
- `show crypto accelerator usage` uses cluster exec as transport but the command itself starts with "show"
- `show time` and `show version` are not cluster exec commands

However, if the consumer sends commands prefixed with `cluster exec`, the index regex should optionally handle it. Decision from CONTEXT.md says to use `(?:cl[[uster]]\s+e[[xec]]\s+)?` prefix. For the commands that actually use cluster exec transport (`show crypto accelerator usage`), this should be added:

```
cisco_ftd_show_crypto_accelerator_usage.textfsm, .*, cisco_ftd, (?:cl[[uster]]\s+e[[xec]]\s+)?sh[[ow]] cry[[pto]] ac[[celerator]] u[[sage]]
```

For `show cluster cpu usage` and `show cluster memory`, the command itself starts with "show cluster" so no prefix needed -- "cluster" is part of the command, not a prefix.

### .raw Fixture File Content

Each `.raw` file should contain the exact command output from `ftd_device_responses.yaml`, with no leading/trailing whitespace issues. The YAML `|2` block scalar indicator means 2-space indent in the source, which should be stripped to produce the raw output.

### Test Commands
```bash
# Quick validation of a single template
pytest tests/test_testcases_exists.py -k "cisco_ftd" -x

# Index ordering check
pytest tests/test_index_order.py -x

# Full structured data validation
pytest tests/test_structured_data_against_parsed_reference_files.py -k "cisco_ftd" -x

# Full suite
pytest tests/ -x
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Separate template per cluster exec variant | One template, index handles prefix | v2.0 design | 19 templates instead of 38 |
| NODE as regular Value | NODE as Filldown | v2.0 design | One header match propagates to all records in block |

## Open Questions

1. **show_version has only 1 node in source data**
   - What we know: ftd_device_responses.yaml only contains fp3140-1 for `show version`. The command was likely run without `cluster exec`.
   - What's unclear: Whether test fixture should fabricate multi-node output.
   - Recommendation: Use the single-node data as-is. The template supports multiple nodes via Filldown NODE. Future data can extend the fixture.

2. **Index abbreviation syntax for "crypto accelerator"**
   - What we know: The abbreviation pattern `cry[[pto]] ac[[celerator]]` follows the convention of minimum unique prefix plus bracketed remainder.
   - What's unclear: Whether FTD CLI actually accepts `cry ac u` as abbreviation.
   - Recommendation: Use the standard abbreviation pattern. The index regex is for dispatch, not CLI validation.

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest 9.0.2 |
| Config file | pyproject.toml |
| Quick run command | `pytest tests/ -k "cisco_ftd" -x` |
| Full suite command | `pytest tests/ -x` |

### Phase Requirements to Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| FTD-01 | show_time parses UTC, LOCALTIME | unit (fixture) | `pytest tests/test_structured_data_against_parsed_reference_files.py -k "cisco_ftd_show_time" -x` | No -- Wave 0 |
| FTD-02 | show_version parses NODE, MODEL, UUID, LSP_VERSION, VDB_VERSION | unit (fixture) | `pytest tests/test_structured_data_against_parsed_reference_files.py -k "cisco_ftd_show_version" -x` | No -- Wave 0 |
| FTD-03 | show_cluster_cpu_usage parses NODE, CPU fields | unit (fixture) | `pytest tests/test_structured_data_against_parsed_reference_files.py -k "cisco_ftd_show_cluster_cpu_usage" -x` | No -- Wave 0 |
| FTD-04 | show_cluster_memory parses NODE, memory fields | unit (fixture) | `pytest tests/test_structured_data_against_parsed_reference_files.py -k "cisco_ftd_show_cluster_memory" -x` | No -- Wave 0 |
| FTD-05 | show_crypto_accelerator_usage parses NODE, crypto fields | unit (fixture) | `pytest tests/test_structured_data_against_parsed_reference_files.py -k "cisco_ftd_show_crypto_accelerator_usage" -x` | No -- Wave 0 |
| FTD-INFR-01 | Index entries with correct ordering | unit | `pytest tests/test_index_order.py -x` | Yes (existing) |
| FTD-INFR-02 | Fixture pairs exist for each template | unit | `pytest tests/test_testcases_exists.py -k "cisco_ftd" -x` | Yes (existing) |
| FTD-INFR-03 | YAML values quoted as strings | unit | `pytest tests/test_structured_data_against_parsed_reference_files.py -k "cisco_ftd" -x` | Yes (existing) |
| FTD-INFR-04 | All templates pass full suite | integration | `pytest tests/ -x` | Yes (existing) |
| FTD-INFR-05 | Cluster templates include NODE field | unit (fixture) | Verified via fixture .yml containing `node:` field | No -- Wave 0 |

### Sampling Rate
- **Per task commit:** `pytest tests/ -k "cisco_ftd" -x`
- **Per wave merge:** `pytest tests/ -x`
- **Phase gate:** Full suite green before `/gsd:verify-work`

### Wave 0 Gaps
- [ ] `tests/cisco_ftd/show_time/cisco_ftd_show_time.raw` + `.yml` -- covers FTD-01
- [ ] `tests/cisco_ftd/show_version/cisco_ftd_show_version.raw` + `.yml` -- covers FTD-02
- [ ] `tests/cisco_ftd/show_cluster_cpu_usage/cisco_ftd_show_cluster_cpu_usage.raw` + `.yml` -- covers FTD-03
- [ ] `tests/cisco_ftd/show_cluster_memory/cisco_ftd_show_cluster_memory.raw` + `.yml` -- covers FTD-04
- [ ] `tests/cisco_ftd/show_crypto_accelerator_usage/cisco_ftd_show_crypto_accelerator_usage.raw` + `.yml` -- covers FTD-05

No framework install needed -- existing `.venv` with pytest 9.0.2 is ready.

## Sources

### Primary (HIGH confidence)
- `/Users/phagen/src/get-asa-stats/ftd_device_responses.yaml` -- actual FTD command output for all 5 commands
- Existing cisco_ftd index entry and templates in project repo -- verified conventions
- Existing v1.0 ASA templates (`cisco_asa_show_cpu.textfsm`, `cisco_asa_show_memory.textfsm`) -- regex pattern precedents
- `.planning/research/ARCHITECTURE.md` -- cluster header format analysis
- `.planning/research/PITFALLS.md` -- known failure modes
- `.planning/phases/04-ftd-foundation-templates/04-CONTEXT.md` -- locked decisions

### Secondary (MEDIUM confidence)
- `.planning/research/SUMMARY.md` -- phase grouping and complexity estimates

### Tertiary (LOW confidence)
- None

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- no new dependencies, existing infrastructure
- Architecture: HIGH -- all 5 command outputs analyzed line-by-line, template designs verified against TextFSM semantics
- Pitfalls: HIGH -- drawn from v1.0 experience and detailed output analysis

**Research date:** 2026-03-18
**Valid until:** Indefinite -- source data and TextFSM are stable
