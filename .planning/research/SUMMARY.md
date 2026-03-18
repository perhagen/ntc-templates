# Research Summary — v2.0 FTD Cluster Templates

**Milestone:** v2.0 — FTD Cluster Templates
**Scope:** 19 unique TextFSM templates for 20 Cisco FTD commands (port-channel 10/20 share one)
**Platform:** cisco_ftd — Cisco Secure Firewall 3140 Threat Defense v7.2.3, 3-node cluster
**Source data:** `/Users/phagen/src/get-asa-stats/ftd_device_responses.yaml`

---

## Key Findings

### Stack (STACK.md)
- **No infrastructure changes needed.** TextFSM, pytest, Poetry all ready.
- cisco_ftd platform already registered in OS_CHOICES and index.
- Three-artifact contract (template + index + fixtures) applies unchanged.
- `cluster exec` prefix handled via optional regex in index, not in template filename.

### Features (FEATURES.md)
- **19 unique templates** covering 20 commands (port-channel 10/20 share one).
- Complexity distribution: 8 LOW, 7 MEDIUM, 3 HIGH, 1 VERY HIGH.
- All commands use cluster-aware output except `show time` and `show traffic | include drop`.
- Three cluster header formats: standard `fp3140-N:\*+`, summary+per-node, bracket headers.

### Architecture (ARCHITECTURE.md)
- **`Value Filldown NODE`** is the foundational pattern for all cluster-aware templates.
- Drop "cluster exec" from template names — it's a transport prefix.
- 8 of 19 templates are direct adaptations of v1.0 ASA patterns.
- 4-phase grouping: Foundation (5) → Tabular (6) → Multi-Section (4) → Complex (4).

### Pitfalls (PITFALLS.md)
- 5 critical pitfalls (P1): header regex, (LOCAL) suffix, summary-vs-node disambiguation, index ordering, Filldown clearing.
- 6 significant pitfalls (P2): empty sections, summary rows, dual line formats, YAML quoting, empty routes, contextless pipe output.
- 5 minor pitfalls (P3): enormous crypto stats, matrix health format, interval sections, hardcoded interfaces, N/A values.

---

## Recommended Phase Structure

| Phase | Name | Templates | Complexity |
|-------|------|-----------|------------|
| 1 | Foundation | 5 | LOW — establish cluster patterns |
| 2 | Tabular Cluster | 6 | MEDIUM — multi-row per-node |
| 3 | Multi-Section | 4 | MEDIUM-HIGH — multiple sections per node |
| 4 | Complex/Novel | 4 | HIGH-VERY HIGH — matrix, hierarchical |

### Phase 1 — Foundation (5 templates)
1. `show_time` — No cluster (baseline)
2. `show_version` — Bracket header format
3. `show_cluster_cpu_usage` — Summary + per-node, simple values
4. `show_cluster_memory` — Summary + per-node, simple values
5. `show_crypto_accelerator_usage` — Per-node, 2 lines each

### Phase 2 — Tabular Cluster (6 templates)
6. `show_cpu_core` — Tabular per-node (28 cores × 3 nodes)
7. `show_asp_drop` — Row-based with Filldown SECTION (v1.0 pattern)
8. `show_cluster_resource_usage` — Tabular (v1.0 pattern)
9. `show_cluster_info_packet_distribution` — Simple table
10. `show_snort_tls_offload_tracker` — Key-value per-node
11. `show_cluster_conn_count` — Inline stats per-node

### Phase 3 — Multi-Section (4 templates)
12. `show_snort_statistics` — 3 counter sections per node
13. `show_asp_inspect_dp_snort` — Table with summary row
14. `show_interface` — Multi-field single record (v1.0 adaptation)
15. `show_traffic_drop` — Pipe-filtered, synthetic name

### Phase 4 — Complex/Novel (4 templates)
16. `show_route` — Standard routing table + NODE
17. `show_cluster_info_load_monitor` — Unit mapping + interval tables
18. `show_cluster_info_health` — Matrix format (most complex)
19. `show_crypto_accelerator_statistics` — Deeply nested hierarchical

---

## Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|------------|
| Cluster header regex mismatches | HIGH | Test with all 3 header formats in Phase 1 |
| Index ordering violations | HIGH | Pre-calculate all 19 entries before adding any |
| show_cluster_info_health matrix | MEDIUM | May need creative transposition approach |
| show_crypto_accelerator_statistics size | MEDIUM | Consider simplified template if full parsing too complex |
| Empty routing tables | LOW | Test with zero-record expected output |

## Confidence: HIGH
All patterns have v1.0 precedent or clear TextFSM solutions. No blockers identified.
