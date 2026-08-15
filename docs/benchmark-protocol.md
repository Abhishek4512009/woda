# Benchmark protocol

## Primary metric

**Median time-to-ε** — wall-clock simulation time until any suit is within `episode.epsilon` metres of the penny. Lower is better. Runs that never reach ε by `t_max` are **failures** (excluded from the median; counted in success rate).

## Secondary metrics

| Metric | Meaning |
|--------|---------|
| Success rate | Fraction of seeds that reach ε by `t_max` |
| Final best distance | Closest suit→penny at episode end (m) |
| Final mean distance | Mean suit→penny at end (m) |
| `d_min` violations | Soft-separation pushes counted over the episode |

## Snapshot workflow (SwarmOpt regression)

```bash
pip install -e ../swarmopt          # sibling checkout
python scripts/run_benchmark.py \
  --worlds calm,spring_tide \
  --seeds 0,1,2 \
  --t-max 25
```

Results:

- `artifacts/metrics/snapshot_<UTC>.json` — full per-run results + leaderboard  
- `artifacts/metrics/latest.json` — copy of the newest snapshot  
- `artifacts/metrics/leaderboard.md` — ranked SwarmOpt table  
- `artifacts/metrics/leaderboard.csv` — same ranks for spreadsheets  

SwarmOpt-only leaderboard (global / local / unified):

```bash
python scripts/run_leaderboard.py --include-baseline --t-max 40
```

## Fixed protocol knobs

1. World YAML (moons, zones, penny, agents, ε)  
2. Deploy / spawn seed per replicate  
3. Controller identity (no hidden randomness beyond seed)  
4. `t_max` printed in the snapshot  

Stratified tide-phase / viscosity leaderboards are planned (Phase 4); v0 snapshots are flat world × controller × seed.

## Episode trace export (SwarmOpt-style CSV)

One seek_penny episode can be exported as a per-timestep CSV with columns
`t, best_distance, mean_distance, violations, controller, world, seed`:

```bash
python scripts/export_trace.py --world configs/worlds/calm.yaml --every 5
# -> artifacts/traces/calm_seek_penny_<seed>.csv
```

Traces are written by `woda/benchmark/trace.py:write_episode_csv` and are
SwarmOpt-benchmark-CSV compatible. `artifacts/` is gitignored, so generated
CSVs are local outputs, not checked in.
