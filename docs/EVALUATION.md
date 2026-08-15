# Evaluation

Static SwarmOpt × WODA leaderboard (checked into the repo).  
Regenerate locally with `python scripts/run_leaderboard.py --include-baseline`, then replace this table if you want to publish new numbers.

**Protocol**

| Knob | Value |
|------|--------|
| Worlds | `calm`, `spring_tide` |
| Controllers | `swarmopt_global`, `swarmopt_local`, `swarmopt_unified` (+ `seek_penny` baseline) |
| Seeds | 0, 1, 2 |
| `t_max` | 40 s |
| ε | 1.0 m (from world YAML) |
| Snapshot | `20260815T162955Z` |

**Primary metric:** median time-to-ε (lower is better). Failures never reach ε by `t_max`.  
**Rank:** success rate ↓, then median time-to-ε ↑, then mean best distance ↑.

## SwarmOpt leaderboard

| Rank | World | Controller | Success | Median time-to-ε | Mean best (m) | Mean d_min viol. | Runs |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | calm | `swarmopt_unified` | 33% | 23.50s | 4.71 | 22.3 | 3 |
| 2 | calm | `swarmopt_local` | 33% | 29.90s | 4.28 | 0.0 | 3 |
| 3 | calm | `swarmopt_global` | 0% | fail | 3.49 | 23.3 | 3 |
| 4 | spring_tide | `swarmopt_global` | 0% | fail | 5.02 | 34.3 | 3 |
| 5 | spring_tide | `swarmopt_unified` | 0% | fail | 5.04 | 0.0 | 3 |
| 6 | spring_tide | `swarmopt_local` | 0% | fail | 5.04 | 99.7 | 3 |

## Baseline (`seek_penny`)

| World | Success | Median time-to-ε | Mean best (m) |
| --- | ---: | ---: | ---: |
| calm | 100% | 20.90s | 0.18 |
| spring_tide | 67% | 38.45s | 1.02 |

## Notes

- New ablation preset: `calm_one_moon` — same calm world with exactly one moon (m1) for 1-vs-8 forcing-complexity comparison; not yet on the leaderboard.
- Greedy `seek_penny` still leads — expected while the SwarmOpt→suit coupling is thin (PSO velocity as swim intent).
- On `calm`, **unified** beats **local** on time-to-ε among SwarmOpt variants that succeed.
- `spring_tide` remains hard for all SwarmOpt presets at this horizon.

See [benchmark-protocol.md](benchmark-protocol.md) for metric definitions.
