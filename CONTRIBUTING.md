# Contributing

Thanks for your interest in improving django-matrix. This is a small library - bug fixes, documentation tweaks, and small features are all welcome.

## Setup

```bash
git clone https://github.com/kmsky/django-matrix
cd django-matrix
uv sync --extra dev
uv run pre-commit install
```

## Running checks

```bash
uv run pytest                  # tests
uv run ruff check .            # lint
uv run ruff format --check .   # formatting
uv run mypy src/               # type-checking
```

## Manual JS smoke test

The widget's JavaScript is not exercised by pytest. After changes to `matrix_widget.js`, run the bundled test app and click through:

```bash
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

Visit `/admin/testapp/sheet/add/` and verify:

- Default-sized grid renders.
- `+ row` / `- row` / `+ col` / `- col` buttons work.
- `min_rows` / `min_cols` bounds hide their remove buttons at the limit.
- Saving persists the JSON; reopening the change page restores the same values.

## Pull requests

- Open an issue first for non-trivial changes so we can agree on scope.
- Keep PRs focused. One change per PR.
- Add tests for new behaviour. Aim for the existing coverage level.
- Update `CHANGELOG.md` under `[Unreleased]`.
- Don't bump the version in your PR - the maintainer handles releases.

## Reporting issues

Please include:

- `django-matrix` version
- Python and Django versions
- A minimal repro (settings + code snippet + expected vs. actual behaviour)
