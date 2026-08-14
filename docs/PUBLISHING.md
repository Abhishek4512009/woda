# Publishing to PyPI

Package name: **`woda`** (available as of prep for 0.1.0).  
Version source: `pyproject.toml` / `woda.__version__`.

## One-time setup

1. Create a PyPI account at https://pypi.org/account/register/
2. Enable 2FA, then create an **API token**: https://pypi.org/manage/account/token/
3. Prefer a project-scoped token after the first upload (scope: `woda`)

Do **not** paste the token into chat. Export it locally:

```bash
export TWINE_USERNAME=__token__
export TWINE_PASSWORD=pypi-Ag……   # full token including pypi- prefix
```

Optional TestPyPI dry run: https://test.pypi.org/manage/account/token/

## Build & upload

```bash
cd ~/code/woda
source .venv/bin/activate
pip install -U build twine

rm -rf dist/ build/ *.egg-info
python -m build
twine check dist/*
twine upload dist/*          # production PyPI
# twine upload --repository testpypi dist/*   # dry run
```

Verify:

```bash
pip install woda
python -c "import woda; print(woda.__version__)"
```

## After a successful publish

- Tag the release: `git tag v0.1.0 && git push origin v0.1.0`
- Bump version in `pyproject.toml` and `woda/__init__.py` before the next upload (PyPI versions are immutable)

## GitHub Actions (optional later)

Trusted Publishing can upload on `v*` tags without storing a long-lived token. Wire that after the first manual upload claims the project name.
