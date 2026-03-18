# Feature Landscape: ASA/FTD TextFSM Template Fields

**Domain:** TextFSM templates for Cisco ASA health monitoring commands
**Researched:** 2026-03-17
**Source:** `mock_device_responses.yaml` from get-asa-stats, existing upstream ntc-templates

## Overview

This document defines the fields each TextFSM template must capture, classified as table stakes (required for health monitoring) vs nice-to-have (useful but not blocking). Field names follow ntc-templates conventions: UPPER_SNAKE_CASE in TextFSM Value declarations, lower_snake_case in YAML test fixtures.

All field recommendations are derived directly from the actual ASA 9.8(4) command output in `mock_device_responses.yaml`.

---

## Command 1: `show version`

**Existing upstream template:** YES (replace -- upstream misses RAM/CPU fields needed for hardware inventory)
**Output type:** Single record (one row)

### Table Stakes Fields

| Field | Data Type | Example Value | Why Required |
|-------|-----------|---------------|-------------|
| `VERSION` | String | `9.8(4)` | Software version identification |
| `UPTIME` | String | `180 days 5 hours` | Primary health metric |
| `HOSTNAME` | String | `cisco-asa` | Device identification |
| `HARDWARE` | String | `ASA5525, 8192 MB RAM, CPU Xeon E5 series 2400 MHz, 1 CPU (8 cores)` | Hardware inventory |
| `IMAGE` | String | `disk0:/asa984-smp-k8.bin` | Running image path |

### Nice-to-Have Fields

| Field | Data Type | Example Value | Notes |
|-------|-----------|---------------|-------|
| `DEVICE_MGR_VERSION` | String | `7.8(2)` | ASDM version |
| `COMPILE_DATE` | String | `12-Jun-18` | Build date |
| `FLASH` | String | `8192MB` | Flash size |
| `INTERFACES` | List | `['Management0/0', 'GigabitEthernet0/0', ...]` | Interface inventory |
| `SERIAL` | List | `['ABC123']` | Asset tracking |
| `RAM` | String | `8192 MB` | Parsed from HARDWARE line; useful if consumer wants numeric memory |
| `CPU_COUNT` | String | `1` | Parsed from HARDWARE line |
| `CPU_CORES` | String | `8` | Parsed from HARDWARE line |

### Design Decision: RAM/CPU Sub-Parsing

The upstream template captures `HARDWARE` as a single blob. For health monitoring, consider parsing the Hardware line into sub-fields (`RAM`, `CPU_COUNT`, `CPU_CORES`). However, this adds template complexity for fields already available via `show memory` and `show cpu core`. **Recommendation:** Keep `HARDWARE` as-is; get RAM/CPU from dedicated commands.

---

## Command 2: `show clock`

**Existing upstream template:** NO (new template)
**Output type:** Single record (one row)

### Table Stakes Fields

| Field | Data Type | Example Value | Why Required |
|-------|-----------|---------------|-------------|
| `TIME` | String | `18:20:45.123` | Current device time |
| `TIMEZONE` | String | `UTC` | Time zone context |
| `DAY_OF_WEEK` | String | `Thu` | Part of timestamp |
| `MONTH` | String | `Feb` | Part of timestamp |
| `DAY` | String | `13` | Part of timestamp |
| `YEAR` | String | `2026` | Part of timestamp |

### Nice-to-Have Fields

None. The clock output is simple enough that all fields are table stakes.

### Data Type Note

Parse as strings, not datetime objects. TextFSM outputs strings; the consumer can assemble a datetime if needed. Keeping separate fields gives the consumer maximum flexibility.

---

## Command 3: `show resource usage detail | i Resource|memory`

**Existing upstream template:** Partial (upstream `show_resource_usage` template works for the tabular format but the pipe-filtered variant shows only memory rows with the header)
**Output type:** Multiple records (one per context with memory data)

### Table Stakes Fields

| Field | Data Type | Example Value | Why Required |
|-------|-----------|---------------|-------------|
| `RESOURCE` | String | `memory(bytes)` | Resource type identifier |
| `CURRENT` | String | `2147483648` | Current memory usage in bytes |
| `PEAK` | String | `2684354560` | Peak memory usage |
| `LIMIT` | String | `4294967296` | Memory limit (0 = unlimited for non-System) |
| `DENIED` | String | `0` | Denied allocation count |
| `CONTEXT` | String | `System` | Context name |

### Nice-to-Have Fields

None. This is a filtered view of `show resource usage` -- all columns are essential.

### Design Decision: Template Reuse

The pipe-filtered output (`| i Resource|memory`) produces the same tabular format as `show resource usage` -- just fewer rows. The existing upstream `show_resource_usage` template should parse this output correctly since it matches on the `Resource Current Peak Limit Denied Context` header line and then captures rows. **Recommendation:** Reuse the `show_resource_usage` template via index entry aliasing, or create a minimal wrapper. Test with the filtered output to confirm.

---

## Command 4: `show memory`

**Existing upstream template:** NO (new template)
**Output type:** Single record (one row)

### Table Stakes Fields

| Field | Data Type | Example Value | Why Required |
|-------|-----------|---------------|-------------|
| `FREE_MEMORY` | String | `4294967296` | Available memory in bytes |
| `FREE_MEMORY_PERCENT` | String | `66` | Percentage free |
| `USED_MEMORY` | String | `2147483648` | Consumed memory in bytes |
| `USED_MEMORY_PERCENT` | String | `34` | Percentage used |
| `TOTAL_MEMORY` | String | `6442450944` | Total memory in bytes |

### Nice-to-Have Fields

| Field | Data Type | Example Value | Notes |
|-------|-----------|---------------|-------|
| `TOTAL_MEMORY_PERCENT` | String | `100` | Always 100%; only include for completeness |

### Data Type Note

Capture numeric values as strings (TextFSM convention). The consumer casts to int. The percentages appear in the output without the `%` sign in the numeric portion -- capture the number only, not the `%` or parentheses.

---

## Command 5: `show cpu`

**Existing upstream template:** NO (new template)
**Output type:** Single record (one row)

### Table Stakes Fields

| Field | Data Type | Example Value | Why Required |
|-------|-----------|---------------|-------------|
| `CPU_5SEC` | String | `15` | 5-second CPU utilization % |
| `CPU_1MIN` | String | `12` | 1-minute CPU utilization % |
| `CPU_5MIN` | String | `10` | 5-minute CPU utilization % |

### Nice-to-Have Fields

None. This is the entire output -- three values from one line.

### Template Complexity Note

This is the simplest template in the set. Single line, three captures. Good candidate for first implementation to validate the development workflow.

---

## Command 6: `show cpu core`

**Existing upstream template:** NO (new template)
**Output type:** Multiple records (one per core)

### Table Stakes Fields

| Field | Data Type | Example Value | Why Required |
|-------|-----------|---------------|-------------|
| `CORE` | String | `0` | Core identifier |
| `CPU_5SEC` | String | `18` | 5-second utilization per core |
| `CPU_1MIN` | String | `15` | 1-minute utilization per core |
| `CPU_5MIN` | String | `12` | 5-minute utilization per core |

### Nice-to-Have Fields

None. All fields are essential for per-core monitoring.

### Relationship to Command 5

`show cpu` gives aggregate; `show cpu core` gives per-core breakdown. The field names for the utilization percentages (`CPU_5SEC`, `CPU_1MIN`, `CPU_5MIN`) should be identical between both templates for consumer consistency. The `CORE` field distinguishes records.

---

## Command 7: `show asp drop`

**Existing upstream template:** YES (replace -- upstream uses hardcoded per-drop-reason fields which is brittle)
**Output type:** Multiple records (one per drop reason) **OR** single record with named fields

### Design Decision: Row-Based vs Column-Based

The upstream template uses a **column-based** approach: every known drop reason gets its own named Value (e.g., `ACL_DROP`, `BAD_TCP_CKSUM`, `SECURITY_FAILED`). This means:
- 117 Value declarations for known drop reasons
- Any new/unknown drop reason triggers an Error state
- Single record output (one giant row with mostly empty fields)

**Recommendation for this project:** Use a **row-based** approach instead:

| Field | Data Type | Example Value | Why |
|-------|-----------|---------------|-----|
| `SECTION` | String | `Frame drop` or `Flow drop` | Which section the drop belongs to |
| `REASON_DESCRIPTION` | String | `Flow is denied by configured rule` | Human-readable reason |
| `REASON_CODE` | String | `acl-drop` | Machine-parseable short code |
| `COUNT` | String | `1234` | Drop count |

Plus a separate capture for metadata:

| Field | Data Type | Example Value | Why |
|-------|-----------|---------------|-----|
| `LAST_CLEARED` | String | `08:23:45 UTC Jan 15 2026 by enable_15` | When counters were last cleared |

### Why Row-Based is Better

1. **Future-proof:** New drop reasons appear automatically without template changes
2. **Simpler template:** ~10 lines of TextFSM vs ~250 lines
3. **Cleaner output:** Only non-zero drops appear as records
4. **Matches the actual data structure:** The output IS a list of reason+count pairs

### Risk

The upstream test fixtures use the column-based format. Switching to row-based means the test fixture YAML structure changes completely. Since this is a private fork that replaces upstream templates, this is acceptable.

---

## Command 8: `show interface` (with traffic stats)

**Existing upstream template:** YES (replace -- upstream captures rate fields but may not match the exact output format from ASA 9.8(4))
**Output type:** Multiple records (one per interface, but get-asa-stats calls it per-interface)

### Table Stakes Fields (Health Monitoring Focus)

| Field | Data Type | Example Value | Why Required |
|-------|-----------|---------------|-------------|
| `INTERFACE` | String | `Ethernet2/1` | Interface identifier |
| `INTERFACE_ZONE` | String | `` (empty in mock) | Security zone/nameif |
| `LINK_STATUS` | String | `up` | Physical link state |
| `PROTOCOL_STATUS` | String | `up` | Protocol state |
| `BANDWIDTH` | String | `10000 Mbps` | Configured bandwidth |
| `MAC_ADDRESS` | String | `70b3.17ff.6541` | Interface MAC |
| `MTU` | String | `1500` | MTU setting |
| `INPUT_PACKETS` | String | `8388608` | Total input packet counter (hardware level) |
| `INPUT_BYTES` | String | `5368709120` | Total input byte counter (hardware level) |
| `OUTPUT_PACKETS` | String | `12345678` | Total output packet counter (hardware level) |
| `OUTPUT_BYTES` | String | `8589934592` | Total output byte counter (hardware level) |
| `ONEMIN_IN_PPS` | String | `25000000` | 1-min input packets/sec |
| `ONEMIN_IN_RATE` | String | `12500000000` | 1-min input bytes/sec |
| `ONEMIN_OUT_PPS` | String | `30000000` | 1-min output packets/sec |
| `ONEMIN_OUT_RATE` | String | `15000000000` | 1-min output bytes/sec |
| `ONEMIN_DROP_RATE` | String | `100` | 1-min drop rate pkts/sec |
| `FIVEMIN_IN_PPS` | String | `24000000` | 5-min input packets/sec |
| `FIVEMIN_IN_RATE` | String | `12000000000` | 5-min input bytes/sec |
| `FIVEMIN_OUT_PPS` | String | `29000000` | 5-min output packets/sec |
| `FIVEMIN_OUT_RATE` | String | `14500000000` | 5-min output bytes/sec |
| `FIVEMIN_DROP_RATE` | String | `95` | 5-min drop rate pkts/sec |

### Nice-to-Have Fields

| Field | Data Type | Example Value | Notes |
|-------|-----------|---------------|-------|
| `HARDWARE_TYPE` | String | `i82599 rev03` | NIC chipset |
| `DUPLEX` | String | `Full-duplex` | Duplex mode |
| `SPEED` | String | `10000 Mbps` | Negotiated speed |
| `IP_ADDRESS` | String | (unassigned) | IP if configured |
| `NETMASK` | String | (unassigned) | Subnet mask |
| `NO_BUFFER` | String | `0` | No buffer counter |
| `INPUT_ERRORS` | String | `0` | Input error counter |
| `CRC` | String | `0` | CRC error counter |
| `OUTPUT_ERRORS` | String | `0` | Output error counter |
| `COLLISIONS` | String | `0` | Collision counter |
| `TRAFFIC_INPUT_PACKETS` | String | `8388608` | Traffic Statistics section input packets |
| `TRAFFIC_INPUT_BYTES` | String | `4294967296` | Traffic Statistics section input bytes |
| `TRAFFIC_OUTPUT_PACKETS` | String | `12345678` | Traffic Statistics section output packets |
| `TRAFFIC_OUTPUT_BYTES` | String | `7516192768` | Traffic Statistics section output bytes |
| `TRAFFIC_DROPPED` | String | `123456` | Traffic Statistics section dropped packets |

### Key Observation

The `show interface` output has TWO sets of counters: hardware-level counters at the top and "Traffic Statistics" counters in the middle. The rate fields (1-min, 5-min) appear in the Traffic Statistics section. The upstream template already captures the rate fields. The hardware-level packet/byte counters are NOT captured by upstream. For health monitoring, the rate fields matter most.

### Upstream Compatibility Note

The upstream template already defines `ONEMIN_IN_PPS`, `ONEMIN_IN_RATE`, etc. These field names should be preserved for compatibility. The upstream template also handles tunnel interfaces, port-channels, and VLANs -- since get-asa-stats only queries specific physical interfaces, simplification is possible but maintaining broader compatibility costs little.

---

## Command 9: `show traffic | i 1 minute|Data|side`

**Existing upstream template:** NO (new template, pipe-filtered)
**Output type:** Multiple records (one per interface+direction pair)

### Table Stakes Fields

| Field | Data Type | Example Value | Why Required |
|-------|-----------|---------------|-------------|
| `INTERFACE` | String | `inside` | Interface nameif |
| `DIRECTION` | String | `in` | Traffic direction |
| `ONEMIN_RATE` | String | `12500` | 1-minute rate in Mbps |
| `FIVEMIN_RATE` | String | `12000` | 5-minute rate in Mbps |

### Nice-to-Have Fields

None. The filtered output is already minimal.

### Parsing Challenge

The output format is unusual -- the interface name appears on the first line with `in` direction, and the `out` direction appears on the next line without repeating the interface name. This requires a TextFSM state machine that carries the interface name forward:

```
inside                              in  12500 Mbps   12000 Mbps
                                   out  15000 Mbps   14500 Mbps
```

The template needs a `Filldown` or similar pattern on `INTERFACE` to associate `out` with the correct interface.

### Data Type Note

The rate values include the unit `Mbps` in the output. Capture only the numeric portion; the unit is always Mbps in this filtered view.

---

## Command 10: `show conn count`

**Existing upstream template:** NO (new template)
**Output type:** Single record (one row)

### Table Stakes Fields

| Field | Data Type | Example Value | Why Required |
|-------|-----------|---------------|-------------|
| `CURRENT` | String | `12345` | Current connection count |
| `MOST_USED` | String | `234567` | Peak connection count |

### Nice-to-Have Fields

None. Two-field output.

### Template Complexity Note

Trivially simple. One line, two numbers. Second-easiest template after `show cpu`.

---

## Command 11: `show resource usage`

**Existing upstream template:** YES (likely reusable as-is)
**Output type:** Multiple records (one per resource)

### Table Stakes Fields

| Field | Data Type | Example Value | Why Required |
|-------|-----------|---------------|-------------|
| `RESOURCE` | String | `Conns` | Resource name |
| `CURRENT` | String | `12345` | Current usage |
| `PEAK` | String | `23456` | Peak usage |
| `LIMIT` | String | `unlimited` | Configured limit |
| `DENIED` | String | `0` | Denied count |
| `CONTEXT` | String | `System` | Context name |

### Nice-to-Have Fields

None. The upstream template already captures exactly these fields.

### Reuse Assessment

The upstream `cisco_asa_show_resource_usage.textfsm` template (examined above) captures `RESOURCE`, `CURRENT`, `PEAK`, `LIMIT`, `DENIED`, `CONTEXT` with a `Required` flag on `RESOURCE`. This matches the mock output format perfectly. **Recommendation:** Keep the upstream template as-is. Test with mock output to confirm.

---

## Command 12: `show traffic | i drop`

**Existing upstream template:** NO (new template, pipe-filtered)
**Output type:** Single record (one row)

### Table Stakes Fields

| Field | Data Type | Example Value | Why Required |
|-------|-----------|---------------|-------------|
| `DROP_RATE` | String | `100` | Packet drop rate in pkts/sec |
| `TOTAL_DROPPED` | String | `123456` | Total packets dropped |

### Nice-to-Have Fields

None. The filtered output is two lines.

### Data Type Note

`DROP_RATE` unit is `pkts/sec` and `TOTAL_DROPPED` is a raw count. Capture only numeric values.

---

## Anti-Features

Features to explicitly NOT build in these templates.

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| Numeric type casting in TextFSM | TextFSM outputs strings; type casting is the consumer's job | Document expected types for consumer |
| Unit strings in field values | Including "Mbps", "bytes", "%" in captured values complicates consumer parsing | Capture numeric portion only |
| Hardcoded drop reason fields (asp drop) | Brittle, requires template updates for every new ASA version | Use row-based parsing |
| Parsing `show interface` without specific interface argument | The global `show interface` output is massive and variable | get-asa-stats already queries per-interface |
| Combined pipe-filter templates | Trying to make one `show traffic` template handle both `| i 1 minute|Data|side` and `| i drop` | Separate templates, separate index entries |

---

## Feature Dependencies

```
show version        -- standalone, no dependencies
show clock          -- standalone, no dependencies
show cpu            -- standalone, no dependencies
show cpu core       -- standalone (shares field naming convention with show cpu)
show memory         -- standalone
show conn count     -- standalone
show resource usage -- standalone (upstream template likely reusable)
show resource usage detail | i Resource|memory -- depends on show resource usage template format
show asp drop       -- standalone (complete rewrite from upstream)
show interface      -- standalone (extends upstream with hardware counters)
show traffic | i 1 minute|Data|side -- standalone (new)
show traffic | i drop               -- standalone (new)
```

No template depends on another template's output. However, the `show resource usage detail | i Resource|memory` template should share field naming with `show resource usage` since they parse the same tabular format.

---

## Template Naming for Pipe-Filtered Commands

The ntc-templates index uses command patterns to match templates. Pipe-filtered commands need special handling:

| Command | Suggested Template Name | Index Entry Pattern |
|---------|------------------------|-------------------|
| `show resource usage detail \| i Resource\|memory` | `cisco_asa_show_resource_usage_detail.textfsm` | Needs investigation -- how does ntc-templates handle pipe filters? |
| `show traffic \| i 1 minute\|Data\|side` | `cisco_asa_show_traffic_stats.textfsm` | Same question |
| `show traffic \| i drop` | `cisco_asa_show_traffic_drop.textfsm` | Same question |

This is a **research flag** for the implementation phase: the ntc-templates index (`index` file) pattern matching for piped commands needs investigation. Netmiko's `use_textfsm=True` performs template lookup based on the full command string including pipe characters.

---

## MVP Recommendation

Prioritize in this order (simplest first to validate workflow, then most valuable):

1. **show cpu** -- simplest template (1 line, 3 fields), validates dev/test workflow
2. **show conn count** -- trivially simple (1 line, 2 fields)
3. **show clock** -- simple (1 line, 6 fields)
4. **show memory** -- simple (3 lines, 5 fields)
5. **show cpu core** -- multi-record variant of show cpu
6. **show traffic | i drop** -- simple (2 lines, 2 fields)
7. **show resource usage** -- verify upstream template works, add test fixture
8. **show resource usage detail | i Resource|memory** -- verify works with upstream or create alias
9. **show version** -- replace upstream (moderate complexity, many fields)
10. **show traffic | i 1 minute|Data|side** -- tricky Filldown parsing
11. **show interface** -- replace upstream (most complex, many fields, multiple output sections)
12. **show asp drop** -- complete rewrite (requires design decision on row vs column approach)

**Rationale:** Start with templates that can be completed in minutes to establish the template-test-validate cycle. End with the templates that require design decisions or complex state machines.

---

## Sources

- `mock_device_responses.yaml` from get-asa-stats project (PRIMARY -- actual ASA 9.8(4) output format)
- Existing upstream ntc-templates: `cisco_asa_show_version.textfsm`, `cisco_asa_show_interface.textfsm`, `cisco_asa_show_asp_drop.textfsm`, `cisco_asa_show_resource_usage.textfsm`
- Existing upstream test fixtures for field naming conventions
- `get_asa_stats.py` for exact command strings used
