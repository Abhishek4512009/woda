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

- Greedy `seek_penny` still leads — expected while the SwarmOpt→suit coupling is thin (PSO velocity as swim intent).
- On `calm`, **unified** beats **local** on time-to-ε among SwarmOpt variants that succeed.
- `spring_tide` remains hard for all SwarmOpt presets at this horizon.

See [benchmark-protocol.md](benchmark-protocol.md) for metric definitions.

## Refresh the static leaderboard

After any SwarmOpt change, regenerate the numbers locally and paste the new
boards into this file (and the README § EVALUACIÓN) to publish them. The
checked-in Markdown **is** the public board — nothing auto-updates it in CI.

```bash
# 1. (once) install a sibling swarmopt checkout for the SwarmOpt controllers
pip install -e ../swarmopt

# 2. run the fixed protocol: worlds calm+spring_tide, seeds 0,1,2, t_max 40s
python scripts/run_leaderboard.py --include-baseline --t-max 40 --seeds 0,1,2
```

**Files produced** (under `artifacts/metrics/`, which is gitignored):

- `snapshot_<UTC>.json` — full per-run results for the whole grid
- `latest.json` — copy of the newest snapshot
- `leaderboard.md` — ranked SwarmOpt-only table (paste into "SwarmOpt leaderboard")
- `leaderboard.csv` — SwarmOpt-only ranks for spreadsheets
- `leaderboard_full.md` / `leaderboard_full.csv` — full table including the
  `seek_penny` baseline (paste the baseline rows into "Baseline (seek_penny)")

**What to paste:**

- Copy the ranked table from `artifacts/metrics/leaderboard.md` into the
  `## SwarmOpt leaderboard` table above (and README § EVALUACIÓN).
- Copy the `seek_penny` rows from `leaderboard_full.md` into the
  `## Baseline (seek_penny)` table (and the README baseline table).
- Update the `Snapshot` knob with the new `<UTC>` stamp from the snapshot file.

> `artifacts/` is gitignored on purpose — the checked-in Markdown here is the
> public, version-controlled board.

See [benchmark-protocol.md](benchmark-protocol.md) for metric definitions and
the [README § EVALUACIÓN "Refresh locally"](../README.md) blurb, which does not
auto-edit the README.
