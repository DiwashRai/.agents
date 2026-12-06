# Project setup

Once per project. Gives `just check` (fails on a broken layout rule) and `just health` (a report
that never fails). Needs `uv` and `just`.

1. Copy this skill's `scripts/layout.py` and `scripts/health.py` into the project's `scripts/`.
2. Leave the copies unedited. They check the one package under `src/`.
3. Add the configuration below, then run `uv sync` and `uv run pre-commit install`.
4. Before any code is written, `just check` must pass and `just health` must run. `just test` fails
   until the first test exists.

## `pyproject.toml`

```toml
[dependency-groups]
dev = [
    "basedpyright>=1.40.2",
    "complexipy>=9.0.0",
    "pre-commit>=4.7.0",
    "pytest>=9.2.0",
    "ruff>=0.17.5",
]

[tool.ruff]
line-length = 100
extend-exclude = [".claude"]

[tool.ruff.lint]
select = [
    "E", "F", "I", "UP", "B", "C4", "SIM", "RET",
    "BLE001",  # broad except
    "PGH003",  # blanket type: ignore
    "RUF100",  # unused noqa
    "ARG",     # unused arguments
    "ERA",     # commented-out code
    "DTZ",     # naive datetimes
]

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["ARG"]  # unused fixtures

[tool.basedpyright]
typeCheckingMode = "standard"
reportImportCycles = "error"

[tool.pytest.ini_options]
testpaths = ["tests"]

# Every file under `src/<package>` is checked as pure unless its path, relative to the package,
# matches one of these patterns. List everything outside `core`: "controller.py" is one file,
# "ui/*" a whole folder. `*` also matches across folders.
[tool.layout]
impure = ["__main__.py", "controller.py", "io.py"]
io_modules = []  # modules a pure file must not import, beyond the built-in list: "PySide6"

# Feature `a` may import feature `b` only when listed here: `a = ["b"]`. Checked by
# `scripts/layout.py`; the declared imports must not form a cycle.
[tool.layout.imports]
```

## `justfile`

```just
set windows-shell := ["pwsh", "-NoLogo", "-NoProfile", "-Command"]

# Format, lint, types and the layout rules. Edits nothing.
check:
    uv run ruff format --check
    uv run ruff check
    uv run basedpyright
    uv run python scripts/layout.py

# Advisory report: length, complexity, cohesion, fan-out, comments. Never fails.
# `just health main` also shows what changed since main.
health base="":
    uv run python scripts/health.py {{ base }}

# Run the tests.
test:
    uv run pytest

# Format and apply safe lint fixes.
fix:
    uv run ruff format
    uv run ruff check --fix
```

## `.pre-commit-config.yaml`

```yaml
repos:
  - repo: local
    hooks:
      - id: check
        name: just check
        entry: just check
        language: system
        pass_filenames: false
        always_run: true
```
