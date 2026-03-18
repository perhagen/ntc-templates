# Phase 2: Upstream Template Replacements - Research

**Researched:** 2026-03-17
**Domain:** TextFSM template replacement for 4 existing upstream cisco_asa templates
**Confidence:** HIGH

## Summary

This phase replaces four existing upstream TextFSM templates with versions tuned to ASA 9.8(4) output: `show version`, `show resource usage`, `show asp drop`, and `show interface`. Each replacement overwrites the existing template file in-place, adds a new ASA 9.8(4) test fixture derived from `mock_device_responses.yaml`, and must handle backward compatibility with existing upstream test fixtures (4 for show_version, 1 for show_resource_usage, 2 for show_asp_drop, 10 for show_interface).

The key challenge is the `show asp drop` complete redesign from 117-column brittle approach to row-based design, and the `show interface` complexity with 10 existing fixture variants (physical, port-channel, tunnel, VLAN, 10gig, DMZ/sub-interfaces). The `show resource usage` upstream template already works for our mock data format and may need only minimal changes. The `show version` replacement is moderate complexity -- the existing template already handles many ASA versions but needs field additions for our target data.

**Primary recommendation:** Tackle in order of increasing complexity: `show resource usage` (evaluate/minimal changes) -> `show version` (moderate rewrite) -> `show asp drop` (complete redesign to row-based) -> `show interface` (extend existing, most fixture variants to validate).

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- Replace existing upstream test fixtures with ASA 9.8(4) fixtures derived from mock_device_responses.yaml
- Attempt backward compatibility with existing upstream fixtures where feasible (especially `show interface` with 10 fixture variants)
- If a replacement template cannot parse an upstream fixture without excessive complexity, replace that fixture with an ASA 9.8(4) version
- Priority order: correctness for ASA 9.8(4) output > backward compatibility with upstream fixtures
- show asp drop: Use row-based design with SECTION, REASON_DESCRIPTION, REASON_CODE, COUNT per drop reason row; two states for section header and individual drop reason lines; each drop reason emits one record via `-> Record`
- show interface: Capture 20+ fields including traffic stats, rates, and hardware counters; must handle multi-block output with `-> Continue.Record` on interface header lines; test against all 10 existing upstream fixture types
- show version: Table stakes VERSION, UPTIME, HOSTNAME, HARDWARE, IMAGE; nice-to-have SERIAL, MAX_INTF, USED_INTF, FIREWALL_MODE, FAILOVER, ASA_EXTRA, MEM_SIZE, FLASH_SIZE; use `Value List` for multi-value fields

### Claude's Discretion
- Exact regex patterns for all templates
- State machine design and transition logic
- Index entry abbreviation breakpoints (following existing ASA patterns)
- How to handle edge cases in upstream fixtures that don't match ASA 9.8(4) format

### Deferred Ideas (OUT OF SCOPE)
None -- discussion stayed within phase scope.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| TMPL-06 | Replacement template for `show version` capturing VERSION, UPTIME, HOSTNAME, HARDWARE, IMAGE (plus nice-to-have fields) | Existing upstream template analyzed (95 lines); 4 upstream fixtures examined covering ASAv, FPR4K, ASA5516, ISA-3000; mock data format confirmed; field list from FEATURES.md |
| TMPL-07 | Replacement template for `show resource usage` capturing RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT per row | Existing upstream template analyzed (19 lines); already uses correct row-based pattern; upstream fixture matches mock data format; may need only fixture addition |
| TMPL-08 | Replacement template for `show asp drop` using row-based design with SECTION, REASON_DESCRIPTION, REASON_CODE, COUNT | Existing upstream template analyzed (244 lines, 117 Value declarations); two upstream fixtures examined; mock data has Frame drop + Flow drop sections with Last clearing lines; row-based design fully specified in CONTEXT.md |
| TMPL-09 | Replacement template for `show interface` capturing 20+ fields including traffic stats, rates, and hardware counters | Existing upstream template analyzed (95 lines, 33 Values); 10 upstream fixtures examined covering physical, port-channel, tunnel, VLAN, 10gig, DMZ sub-interfaces; mock data provides single-interface output format |
</phase_requirements>

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| TextFSM | >= 1.1.0 | Template parsing engine | ntc-templates core dependency |
| Python | 3.14 | Test execution | Project .venv already configured from Phase 1 |
| pytest | 9.0.2 | Template validation | ntc-templates test framework |

No new dependencies. All work uses existing ntc-templates infrastructure established in Phase 1.

### Test Commands
```bash
# Per-template quick test
.venv/bin/pytest tests/cisco_asa/show_version/ --ignore=tests/test_development_scripts.py --ignore=tests/test_tasks.py -v --tb=short

# Full cisco_asa suite
.venv/bin/pytest tests/ -k "cisco_asa" --ignore=tests/test_development_scripts.py --ignore=tests/test_tasks.py -v --tb=short

# Index ordering (must pass after any index edit)
.venv/bin/pytest tests/test_index_order.py -x

# Full suite (final validation)
.venv/bin/pytest tests/ --ignore=tests/test_development_scripts.py --ignore=tests/test_tasks.py -q
```

## Architecture Patterns

### Three-Artifact Contract (Established in Phase 1)
Every template replacement requires:
1. **Template file** overwrite at `ntc_templates/templates/cisco_asa_{command}.textfsm`
2. **Index entry** -- already exists for all 4 templates, may need field/abbreviation updates
3. **Test fixture pair** -- new `.raw` + `.yml` added; existing upstream fixtures retained where compatible

### Pattern 1: Single-Block (show version)
Values accumulate across lines; single implicit record emitted at EOF. No `Record` action. Use `Value List` for multi-value fields (INTERFACES, SERIAL).

### Pattern 2: Tabular Multi-Row (show resource usage)
`Value Required RESOURCE` ensures empty rows are not emitted. Each data line triggers `-> Record`.

### Pattern 3: Row-Based with Sections (show asp drop -- NEW)
Two-state design:
- **Start state**: matches section headers ("Frame drop:", "Flow drop:"), captures SECTION via Filldown or similar
- **Record state**: matches individual drop reason lines, captures REASON_DESCRIPTION, REASON_CODE, COUNT, emits `-> Record`

Key format of each drop reason line:
```
  Flow is denied by configured rule (acl-drop)                            1234
  Description text here (reason-code)                               COUNT
```

### Pattern 4: Multi-Block with Continue (show interface)
`-> Continue.Record` on interface header line emits previous record AND starts capturing new one. Handles interfaces with and without Hardware/Traffic Statistics sections.

### Recommended Implementation Order
```
1. show_resource_usage  -- Simplest; upstream template likely adequate; add fixture only
2. show_version         -- Moderate; extend upstream template; backward-compatible with 4 fixtures
3. show_asp_drop        -- Complete redesign; row-based replaces column-based; replace 2 fixtures
4. show_interface       -- Most complex; 10 existing fixtures; add new fields carefully
```

### Anti-Patterns to Avoid
- **Hardcoded per-counter Values (asp drop):** The upstream 117-Value approach is exactly what we are replacing. Row-based design is mandated.
- **Breaking backward compatibility unnecessarily:** Try to keep upstream fixtures working; only replace when the new template fundamentally cannot parse old format (which will happen for show_asp_drop since we change the output schema entirely).
- **Non-string YAML values:** Always quote every value in `.yml` fixtures including `"0"`, `""`, `"unlimited"`.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Template testing | Custom test scripts | Existing pytest framework (`test_structured_data_against_parsed_reference_files.py`) | Framework handles discovery, comparison, and error reporting |
| Index entry validation | Manual ordering checks | `test_index_order.py` | Catches ordering violations automatically |
| Template development iteration | Guessing at regex patterns | `python -m textfsm <template> <raw_file>` CLI | Interactive development with immediate feedback |
| Fixture generation | Hand-writing YAML | Parse template against raw, then format output as YAML | Ensures fixture matches actual parse output |

## Common Pitfalls

### Pitfall 1: show_asp_drop Fixture Schema Change
**What goes wrong:** The upstream asp_drop fixtures use 117 flat keys (one per drop reason). The new row-based design uses 4 keys per record (SECTION, REASON_DESCRIPTION, REASON_CODE, COUNT). Both upstream fixtures MUST be replaced -- they cannot work with the new schema.
**How to avoid:** Accept that both `cisco_asa_show_asp_drop.raw` and `cisco_asa_show_asp_drop2.raw` fixtures need new `.yml` files matching the row-based schema. Parse the existing `.raw` files with the new template and generate `.yml` from the output.

### Pitfall 2: show_interface DMZ/VLAN Sub-Interfaces Without Hardware Lines
**What goes wrong:** The primary fixture `cisco_asa_show_interface.raw` contains DMZ, outside, and inside interfaces that have NO Hardware line, NO bandwidth, NO duplex/speed, and NO hardware-level counters. They jump straight from the interface header to Description/MAC/IP/Traffic Statistics. The template must handle this gracefully with empty values.
**How to avoid:** The existing upstream template already handles this (the DMZ/outside/inside entries in the fixture show empty hardware_type, bandwidth, duplex, speed). Preserve this behavior. The `-> Continue.Record` on the interface header line handles the transition.

### Pitfall 3: show_interface Missing Traffic Statistics on Port-Channel Members
**What goes wrong:** The port-channel fixture (`cisco_asa_show_interface_po.raw`) has member interfaces with hardware counters but NO Traffic Statistics section. The Port-channel1 interface itself has NO hardware counters. Rate fields will be empty for these.
**How to avoid:** All rate fields (ONEMIN_IN_PPS, etc.) must remain optional (not `Required`). Only INTERFACE should be `Required`.

### Pitfall 4: show_version Hardware Line Variants
**What goes wrong:** The Hardware line format varies across ASA models:
- `Hardware:   ASA5525, 8192 MB RAM, CPU Xeon E5 series 2400 MHz, 1 CPU (8 cores)` (ASA 9.8(4) mock)
- `Hardware:   ASAv, 2048 MB RAM, CPU Pentium II 1800 MHz,` (version1 -- trailing comma)
- `Hardware:   FPR4K-SM-12` (version2 -- no RAM/CPU info)
- `Hardware:   ASA5516, 8192 MB RAM, CPU Atom C2000 series 2416 MHz, 1 CPU (8 cores)` (version3)
- `Hardware:   ISA-3000-2C2F, 8192 MB RAM, CPU Atom C2000 series 1250 MHz, 1 CPU (4 cores)` (version4)
**How to avoid:** The regex for HARDWARE must use a permissive pattern like `(.+?)` with trailing whitespace or end-of-line anchor. The existing upstream template uses `^Hardware:\s+${HARDWARE},?\s*$$` which already handles the trailing comma variant.

### Pitfall 5: show_asp_drop "Last clearing" Line Position
**What goes wrong:** The mock data has "Last clearing:" inside the Frame drop section, but the upstream fixtures have "Last clearing:" AFTER the Frame drop section (before "Flow drop:"). The template must handle both positions.
**How to avoid:** Match "Last clearing:" in both states (Start/Frame drop state and Flow drop state). Do NOT emit it as a Record -- it's metadata. Consider capturing it as a separate non-record Value, or simply skip it.

### Pitfall 6: show_interface `tx hangs` Line Variant
**What goes wrong:** The mock data has `0 input reset drops, 0 output reset drops, 0 tx hangs` but the upstream fixture has `0 input reset drops, 0 output reset drops` (no tx hangs). The template regex must handle both.
**How to avoid:** Make the `tx hangs` portion optional in the regex: `^\s+\d+\s+input\s+reset\s+drops,\s+\d+\s+output\s+reset\s+drops(,\s+\d+\s+tx\s+hangs)?`

## Code Examples

### show_asp_drop Row-Based Design (New Template)
```
Value Filldown SECTION (.+?)
Value Required REASON_DESCRIPTION (.+?)
Value Required REASON_CODE (\S+)
Value COUNT (\d+)

Start
  ^(Frame|Flow)\s+drop: -> Continue
  ^${SECTION}\s+drop:
  ^\s+.+\(${REASON_CODE}\)\s+${COUNT} -> Continue
  ^\s+${REASON_DESCRIPTION}\s+\(\S+\)\s+\d+ -> Record
  ^Last\s+clearing:
  ^\s*$$
  ^. -> Error
```

Note: The exact regex requires careful tuning. The drop reason lines have this format:
```
  Flow is denied by configured rule (acl-drop)                            1234
```
The description and code are separated by the parenthetical code, and the count is right-aligned with variable whitespace. A working approach:
```
^\s+${REASON_DESCRIPTION}\s+\(${REASON_CODE}\)\s+${COUNT}\s*$$ -> Record
```

### show_resource_usage (Existing Pattern -- Likely Reusable)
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
  ^${RESOURCE}\s+${CURRENT}\s+${PEAK}\s+${LIMIT}\s+${DENIED}\s+${CONTEXT}\s*$$ -> Record
  ^S\s+=\s+System:\s+Combined\s+context\s+limits
  ^\s*$$
  ^.* -> Error "LINE NOT FOUND"
```
This is the exact existing upstream template. The mock data for `show resource usage` uses the same tabular format. Verify by running the existing template against a fixture created from mock data.

### show_version Key Regex Patterns
```
# Version line
^.*Software\sVersion\s${VERSION}

# Hostname and uptime
^${HOSTNAME}\s+up\s+${UPTIME}

# Hardware (permissive -- handles trailing comma, no RAM info, etc.)
^Hardware:\s+${HARDWARE},?\s*$$

# Serial (List type for multiple serials)
^Serial\sNumber:\s${SERIAL}

# Interfaces (List type)
^\s*\d+:\s.\S+\s*${INTERFACES}
```

### show_interface Key Additions for Phase 2
The existing upstream template already captures rate fields (ONEMIN_IN_PPS, etc.). New fields to add:
```
Value INPUT_PACKETS (\d+)
Value INPUT_BYTES (\d+)
Value OUTPUT_PACKETS (\d+)
Value OUTPUT_BYTES (\d+)
Value NO_BUFFER (\d+)
Value INPUT_ERRORS (\d+)
Value CRC (\d+)
Value OUTPUT_ERRORS (\d+)
Value COLLISIONS (\d+)
```

With matching rules:
```
^\s+${INPUT_PACKETS}\s+packets\s+input,\s+${INPUT_BYTES}\s+bytes,\s+${NO_BUFFER}\s+no\s+buffer
^\s+${INPUT_ERRORS}\s+input\s+errors,\s+${CRC}\s+CRC,
^\s+${OUTPUT_PACKETS}\s+packets\s+output,\s+${OUTPUT_BYTES}\s+bytes,\s+\d+\s+underruns
^\s+${OUTPUT_ERRORS}\s+output\s+errors,\s+${COLLISIONS}\s+collisions,
```

## Backward Compatibility Analysis

### show_version (4 upstream fixtures)
| Fixture | ASA Model | Key Differences | Compatible? |
|---------|-----------|-----------------|-------------|
| version1 | ASAv 9.5(2) | `Model Id` field, trailing comma on Hardware, smart licensing | HIGH -- existing fields all present |
| version2 | FPR4K 9.8(3) | No IMAGE, no interfaces list, `<context>` suffix on version, failover cluster line | MEDIUM -- needs testing, may need regex adjustments |
| version3 | ASA5516 9.9(2) | SSP OS line, encryption hardware section, cluster members | HIGH -- standard format |
| version4 | ISA-3000 9.16(3) | `The Running Activation Key feature:` warning line, SSP OS | HIGH -- handled by existing skip rules |

**Assessment:** All 4 fixtures should work with a replacement template that preserves the existing skip rules. The version2 fixture is the riskiest -- it has `<context>` appended to the version line and no System image file line.

### show_resource_usage (1 upstream fixture)
**Assessment:** The mock data uses the exact same tabular format as the upstream fixture. The existing template should parse both without modification. Only need to add a new fixture from mock data.

### show_asp_drop (2 upstream fixtures)
**Assessment:** INCOMPATIBLE. The new row-based schema (SECTION, REASON_DESCRIPTION, REASON_CODE, COUNT per record) is fundamentally different from the old 117-column schema. Both upstream `.yml` fixtures must be regenerated. The `.raw` files can be retained -- the new template should parse them into the row-based format.

### show_interface (10 upstream fixtures)
| Fixture | Content | Risk |
|---------|---------|------|
| show_interface | 3 physical + 3 DMZ/VLAN sub-interfaces | LOW -- existing pattern |
| show_interface1-5 | Various physical interface combinations | LOW -- standard format |
| show_interface_10gig | 10GigE interfaces | LOW -- standard format |
| show_interface_po | Port-channel + members | MEDIUM -- no Traffic Stats on some |
| show_interface_tun | Tunnel interfaces | MEDIUM -- Virtual Tunnel, N/A MAC, tunnel-specific fields |
| show_interface_vlans | VLAN interfaces | LOW -- sub-interface variant |

**Assessment:** Adding new fields (INPUT_PACKETS, INPUT_BYTES, etc.) means all 10 `.yml` fixtures must be updated to include the new keys (with empty strings for interfaces that lack hardware counters). The `.raw` files are retained. This is the highest-effort fixture update in the phase.

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| 117-column asp_drop | Row-based asp_drop | This phase | Future-proof; new drop reasons auto-captured |
| show_version without RAM/hardware detail | Extended field set | This phase | Better hardware inventory |
| show_interface without hw counters | 20+ fields including hw counters | This phase | Complete traffic statistics |

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest 9.0.2 |
| Config file | pyproject.toml |
| Quick run command | `.venv/bin/pytest tests/cisco_asa/show_{command}/ --ignore=tests/test_development_scripts.py --ignore=tests/test_tasks.py -v --tb=short` |
| Full suite command | `.venv/bin/pytest tests/ --ignore=tests/test_development_scripts.py --ignore=tests/test_tasks.py -q` |

### Phase Requirements -> Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| TMPL-06 | show version parses ASA 9.8(4) output into VERSION, UPTIME, HOSTNAME, HARDWARE, IMAGE + extras | unit | `.venv/bin/pytest tests/cisco_asa/show_version/ --ignore=tests/test_development_scripts.py --ignore=tests/test_tasks.py -v -x` | Fixture needed (Wave 0) |
| TMPL-07 | show resource usage parses tabular rows into RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT | unit | `.venv/bin/pytest tests/cisco_asa/show_resource_usage/ --ignore=tests/test_development_scripts.py --ignore=tests/test_tasks.py -v -x` | Fixture needed (Wave 0) |
| TMPL-08 | show asp drop parses row-based output into SECTION, REASON_DESCRIPTION, REASON_CODE, COUNT per row | unit | `.venv/bin/pytest tests/cisco_asa/show_asp_drop/ --ignore=tests/test_development_scripts.py --ignore=tests/test_tasks.py -v -x` | Fixture needed + existing .yml regeneration (Wave 0) |
| TMPL-09 | show interface parses 20+ fields including traffic stats and hardware counters | unit | `.venv/bin/pytest tests/cisco_asa/show_interface/ --ignore=tests/test_development_scripts.py --ignore=tests/test_tasks.py -v -x` | Fixture needed + existing .yml updates (Wave 0) |

### Sampling Rate
- **Per task commit:** `.venv/bin/pytest tests/cisco_asa/show_{command}/ --ignore=tests/test_development_scripts.py --ignore=tests/test_tasks.py -v -x`
- **Per wave merge:** `.venv/bin/pytest tests/ -k "cisco_asa" --ignore=tests/test_development_scripts.py --ignore=tests/test_tasks.py -q`
- **Phase gate:** `.venv/bin/pytest tests/ --ignore=tests/test_development_scripts.py --ignore=tests/test_tasks.py -q` (full suite green)

### Wave 0 Gaps
- [ ] `tests/cisco_asa/show_version/cisco_asa_show_version_asa984.raw` -- ASA 9.8(4) fixture from mock data
- [ ] `tests/cisco_asa/show_version/cisco_asa_show_version_asa984.yml` -- expected parse output
- [ ] `tests/cisco_asa/show_resource_usage/cisco_asa_show_resource_usage2.raw` -- ASA 9.8(4) fixture from mock data
- [ ] `tests/cisco_asa/show_resource_usage/cisco_asa_show_resource_usage2.yml` -- expected parse output
- [ ] `tests/cisco_asa/show_asp_drop/cisco_asa_show_asp_drop.yml` -- REGENERATE for row-based schema
- [ ] `tests/cisco_asa/show_asp_drop/cisco_asa_show_asp_drop2.yml` -- REGENERATE for row-based schema
- [ ] `tests/cisco_asa/show_asp_drop/cisco_asa_show_asp_drop_asa984.raw` -- ASA 9.8(4) fixture from mock data
- [ ] `tests/cisco_asa/show_asp_drop/cisco_asa_show_asp_drop_asa984.yml` -- expected parse output
- [ ] `tests/cisco_asa/show_interface/cisco_asa_show_interface_asa984.raw` -- ASA 9.8(4) fixture from mock data
- [ ] `tests/cisco_asa/show_interface/cisco_asa_show_interface_asa984.yml` -- expected parse output
- [ ] All 10 existing show_interface `.yml` files updated to include new fields (empty strings for hw counters)

## Open Questions

1. **show_resource_usage: Rewrite or reuse?**
   - What we know: The existing upstream template uses the exact same tabular format as the mock data. Fields match (RESOURCE, CURRENT, PEAK, LIMIT, DENIED, CONTEXT).
   - What's unclear: Whether the leading whitespace on data rows in mock data (` memory(bytes)` vs `Telnet` in upstream) could cause issues with the regex `^${RESOURCE}`.
   - Recommendation: Test the existing template against mock data first. Only rewrite if it fails. The `(.+?)` regex for RESOURCE should handle leading whitespace, but the `Required` flag means empty-looking resource names would be skipped.

2. **show_version: How many nice-to-have fields to include?**
   - What we know: CONTEXT.md lists SERIAL, MAX_INTF, USED_INTF, FIREWALL_MODE, FAILOVER, ASA_EXTRA, MEM_SIZE, FLASH_SIZE as nice-to-have.
   - What's unclear: The existing upstream template already captures SERIAL, MAX_INTF, FAILOVER, FLASH, MODEL, LICENSE_MODE, LICENSE_STATE, LAST_MOD, CLUSTER, MAX_VLANS, INTERFACES, COMPILE_DATE, DEVICE_MGR_VERSION. Adding all of these to the replacement would maximize backward compatibility.
   - Recommendation: Keep all existing upstream fields plus add any new ones from the mock data. This maximizes backward compatibility with existing fixtures.

3. **show_interface: New fields in all 10 fixture YMLs**
   - What we know: Adding INPUT_PACKETS, INPUT_BYTES, OUTPUT_PACKETS, OUTPUT_BYTES, NO_BUFFER, INPUT_ERRORS, CRC, OUTPUT_ERRORS, COLLISIONS means every existing `.yml` fixture must include these keys.
   - What's unclear: Whether DMZ/VLAN sub-interfaces that lack hardware counter lines should have `""` or `"0"` for these fields.
   - Recommendation: Use `""` (empty string) for any field not present in the raw output. This matches the existing convention for fields like `hardware_type`, `bandwidth`, etc. on sub-interfaces.

## Sources

### Primary (HIGH confidence)
- Direct inspection of all 4 existing upstream templates (cisco_asa_show_version.textfsm, cisco_asa_show_resource_usage.textfsm, cisco_asa_show_asp_drop.textfsm, cisco_asa_show_interface.textfsm)
- Direct inspection of all 17 existing upstream test fixtures (.raw + .yml pairs)
- Direct inspection of mock_device_responses.yaml (ASA 9.8(4) output for all 4 commands)
- Phase 1 templates (show_cpu_core.textfsm) as pattern reference
- Test execution: 247 cisco_asa tests currently passing

### Secondary (MEDIUM confidence)
- `.planning/research/FEATURES.md` -- field specifications per command
- `.planning/research/ARCHITECTURE.md` -- three-artifact contract, index ordering rules
- `.planning/research/PITFALLS.md` -- YAML quoting, index ordering, backward compatibility

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- inherited from Phase 1, no new dependencies
- Architecture: HIGH -- all patterns verified against existing working templates and test fixtures
- Pitfalls: HIGH -- identified from direct inspection of upstream templates, fixtures, and mock data differences
- Backward compatibility: HIGH -- all 17 fixtures examined; compatibility assessment per-fixture documented

**Research date:** 2026-03-17
**Valid until:** 2026-04-17 (stable domain -- TextFSM and ntc-templates conventions do not change frequently)
