# Development setup

## Local workspace

```bash
cd ~/code/woda
```

Open in Cursor: **File → Open Folder** → `~/code/woda`

## SwarmOpt (sibling project)

```bash
cd ~/code/swarmopt
pip install -e .
```

Once the WODA adapter exists:

```bash
cd ~/code/woda
pip install -e ../swarmopt
```

## Python environment

```bash
cd ~/code/woda
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

Requires Python ≥ 3.9.

## Smoke test

```bash
pytest -q
python scripts/run_sample_world.py --world configs/worlds/calm.yaml
```

Figures land in `artifacts/` (`calm_frame.png`, `calm_track.png`).

## Realtime viewer

Easiest path — from the repo root:

```bash
./start
```

That script creates `.venv` if needed, runs `pip install -e ".[viz]"`, then opens the live window. Pass a world or flags through:

```bash
./start configs/worlds/calm.yaml --realtime 2
```

Keys: **p** / **space** pause, **r** restart, **q** quit.

If you see `No module named 'woda'`, Python can’t see the package. Use `./start`, or:

```bash
source .venv/bin/activate
pip install -e ".[viz]"
python scripts/run_realtime.py --world configs/worlds/spring_tide.yaml
```

## Performance snapshots (SwarmOpt regression)

Primary metric: **median time-to-ε** (see [benchmark-protocol.md](benchmark-protocol.md)).

```bash
source .venv/bin/activate
pip install -e ../swarmopt
python scripts/run_benchmark.py --t-max 25 --seeds 0,1,2
# or SwarmOpt-focused ranked table:
python scripts/run_leaderboard.py --include-baseline --t-max 40
```

Results land in `artifacts/metrics/` (`latest.json`, `leaderboard.md`, `leaderboard.csv`). Re-run after SwarmOpt changes and compare to the previous `snapshot_*.json`.
