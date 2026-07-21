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