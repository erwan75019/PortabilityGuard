# PortabilityGuard

PortabilityGuard is a planned Python static-analysis library for detecting code
that may behave differently on Windows, Linux, and macOS. Its goal is to help
developers identify portability risks early, with findings that are predictable,
actionable, and suitable for both automation and local development.

> [!IMPORTANT]
> PortabilityGuard is at an early foundation stage. The package can be installed
> and imported, but the analysis engine, portability rules, and command-line
> interface have not been implemented yet.

## Scope

The project will eventually provide:

- a single-pass Python AST analysis engine;
- independent, testable portability rules;
- normalized findings exposed through a Python API; and
- a command-line interface built on the same public API.

The planned design is documented in
[docs/architecture.md](docs/architecture.md).

## Requirements

- Python 3.10 or newer
- `pip`

## Installation

Create an isolated environment and install the package in editable mode with
the development tools.

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

On Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

The base package can be installed without development tools by omitting the
extra:

```bash
python -m pip install -e .
```

## Development checks

Run the complete test suite with coverage:

```bash
python -m pytest
```

Check formatting and linting:

```bash
python -m black --check .
python -m ruff check .
```

To apply Black formatting locally, run `python -m black .`.

Install the pre-commit hook once after installing the development dependencies:

```bash
python -m pre_commit install
```

Run every configured quality check against the complete repository at any time:

```bash
python -m pre_commit run --all-files
```

Public modules, classes, and functions must use type annotations and NumPy-style
docstrings. Contributions should remain focused and include tests for new
behavior.

## Continuous integration

Pull requests targeting `main` run the test suite on Ubuntu, Windows, and macOS
with representative Python 3.10 and 3.12 environments. A separate quality job
checks Black, Ruff, and every pre-commit hook. The same workflows also run after
changes are merged into `main`.

## Contributing

1. Open or select an issue that defines the change.
2. Create a focused branch from an up-to-date `main` branch.
3. Implement the change with tests and run the development checks above.
4. Create a meaningful commit that references the issue when appropriate.
5. Open a pull request against `main` and link the issue.
6. Request a peer review and resolve review or CI feedback.
7. Merge only after the required review and CI checks succeed.

## License

PortabilityGuard is distributed under the MIT License. See
[LICENSE](LICENSE) for the full text.
