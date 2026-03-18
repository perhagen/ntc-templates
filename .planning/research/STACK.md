# Stack Research — v2.0 FTD Cluster Templates

**Focus:** Technology stack analysis for 20 cisco_ftd TextFSM templates
**Confidence:** HIGH across all areas

---

## TextFSM Engine

TextFSM >= 1.1.0 supports all cluster-aware parsing techniques needed:

- **Filldown** — Carry node identity across rows (proven in `show_asp_drop.textfsm` with `Value Filldown SECTION`)
- **Multi-state FSMs** — For per-node sections (proven in `show_failover.textfsm` with 4 states, 20+ List values)
- **List values** — For accumulating multiple items per record
- **Required modifier** — For filtering incomplete records
- **EOF implicit record** — For single-record templates

No engine changes or upgrades needed.

## Platform Registration

**cisco_ftd is already registered in the project:**

- Present in `OS_CHOICES` in `test_index_order.py`
- One existing FTD-specific template: `cisco_ftd_show_vpn-sessiondb_anyconnect.textfsm`
- Two shared ASA/FTD templates: `show_arp`, `ping`
- `tests/cisco_ftd/` directory exists with 3 fixture pairs

No platform setup work needed — just add templates, index entries, and test fixtures.

## Test Framework

The existing pytest infrastructure auto-discovers new templates:

- `test_testcases_exists.py` — Verifies every indexed template has test fixtures
- `test_index_order.py` — Verifies index ordering (longest filename first within platform)
- Template-specific tests run via `pytest tests/ -k "cisco_ftd_show_..."`
- Raw + YAML fixture pairs in `tests/cisco_ftd/{command_dir}/`

Zero test code changes needed.

## Template Naming Conventions

### Standard commands
`cisco_ftd_show_cluster_cpu_usage.textfsm` → matches `show cluster cpu usage`

### Cluster exec prefix
Use optional prefix in index regex, not separate template names. Following ASA precedent where `failover exec` is handled via optional regex prefix:
- Pattern: `(?:cl[[uster]]\s+e[[xec]]\s+)?` in the index Template column
- Template file named without the `cluster_exec_` prefix
- Example: `cisco_ftd_show_asp_drop.textfsm` matches both `show asp drop` and `cluster exec show asp drop`

### Pipe-filtered commands
Synthetic naming (proven in v1.0):
- `show traffic | include drop` → `cisco_ftd_show_traffic_drop.textfsm`

### Port-channel variants
`show interface port-channel 10` and `show interface port-channel 20` have identical output format — one template handles both.

## Index File

- New cisco_ftd entries go into the index file alphabetically by platform
- Longest filename first within the cisco_ftd group (CI enforced)
- Template column contains the regex command pattern
- Hostname column is `[[\w.-]]+` (standard)

## Roadmap Implications

- **No infrastructure phase needed** — stack is ready for immediate template development
- Templates can be developed from day one; each follows the three-artifact contract
- Recommend phasing by complexity: simple flat → tabular cluster → hierarchical → pipe-filtered
