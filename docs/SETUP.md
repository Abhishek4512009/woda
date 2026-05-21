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

## Python environment (when code lands)

```bash
cd ~/code/woda
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt   # added in Phase 1
```
