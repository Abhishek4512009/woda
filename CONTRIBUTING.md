# Contributing to WODA

Contributions are warmly welcome.

This repo doesn't currently accept automated/agent-submitted PRs without a human contributor who can discuss the change.

## Ways to contribute

### Report bugs

Open an issue at https://github.com/SioKCronin/woda/issues

Please include:

- Your operating system name and version
- Python version and how you installed WODA (`pip install -e .`, etc.)
- World config used (if relevant), e.g. `configs/worlds/calm.yaml`
- Detailed steps to reproduce the bug

### Fix bugs

Browse issues tagged **bug** and **help wanted**. Those are open to whoever wants to implement a fix.

### Implement features

Browse issues tagged **enhancement** and **help wanted**. Items tagged **first-timers-only** are good starting points.

Useful directions while the project is early:

- Phase 2 agent physics (drag ∝ ν, `d_min` separation, boundaries)
- Phase 3 SwarmOpt adapter and episode driver
- World configs, tide regression fixtures, and visualization polish
- Docs: physics notes, benchmark protocol, examples

See [docs/DEVELOPMENT_PLAN.md](docs/DEVELOPMENT_PLAN.md) for the full roadmap.
### Write documentation

Docs improvements are always useful — README clarity, `docs/physics.md`, docstrings, or short write-ups of world presets and scoring.

### Submit feedback

File an issue at https://github.com/SioKCronin/woda/issues

If you are proposing a feature:

- Explain in detail how it would work
- Keep the scope as narrow as possible
- Note how it relates to SwarmOpt (WODA is a downstream consumer, not a fork)
- Remember this is a volunteer-driven project — contributions are welcome

## Development setup

See [docs/SETUP.md](docs/SETUP.md). Short version:

```bash
cd ~/code/woda
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
```

For SwarmOpt co-development:

```bash
pip install -e ../swarmopt
```

## Pull requests

1. Fork and create a branch from `main`
2. Add or update tests when behavior changes
3. Run `pytest -q` before opening the PR
4. Describe the motivation and how you tested the change

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE.md).

---

These guidelines were adapted from [SwarmOpt](https://github.com/SioKCronin/swarmopt) and [PySwarms](https://github.com/ljvmiranda921/pyswarms).
