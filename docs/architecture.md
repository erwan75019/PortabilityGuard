# Architecture

This document describes the implemented PortabilityGuard analysis core and the
boundaries reserved for future detector rules and a command-line interface. The
core parses in-memory Python source, coordinates explicitly supplied rules, and
returns normalized diagnostics without executing the analyzed code.

## Design goals

PortabilityGuard should remain easy to extend without coupling individual rules
to orchestration or presentation concerns. The design favors deterministic
analysis, explicit types, small public interfaces, and unit-testable components.

## Implemented analysis flow

```text
analyze_source(source, filename, rules)
    |
    v
Parse source once into an AST
    |
    v
Apply independent portability rules
    |
    v
Normalize and order findings
    |
Return findings through the Python API
```

### 1. Parse source once

`AnalysisEngine.analyze()` calls `ast.parse()` once for each source string. Every
rule receives the same `ast.AST` instance and the same immutable `SourceContext`,
which contains the original source text and its caller-provided path. The core
performs no filesystem I/O and never evaluates or executes the source.

Invalid Python is converted from `SyntaxError` into `AnalysisSyntaxError`. The
exception exposes the path, a one-based line, a zero-based column, and the parser
message so future interfaces do not need to expose raw parser tracebacks.

### 2. Apply independent rules

The `Rule` protocol defines one method:

```python
def analyze(
    tree: ast.AST,
    context: SourceContext,
) -> Iterable[Finding]: ...
```

Each rule inspects the shared AST without depending on another rule. Rules are
provided explicitly to the API or engine; there is no hidden registry or global
mutable state. This keeps future detectors independently testable and allows
callers to select or compose them without engine special cases.

Rules must not print output, terminate the process, or parse source again. Their
only analysis result will be zero or more findings.

### 3. Normalize findings

Rules return immutable `Finding` values containing a rule identifier, message,
`Severity`, path, one-based line, and zero-based column. The model validates its
required text and location fields.

The engine sorts aggregated findings primarily by path, line, column, and rule
identifier. Severity and message provide deterministic tie-breakers when those
primary fields are identical. The result is returned as an immutable tuple.

### 4. Expose the API and reserve the CLI boundary

`analyze_source()` is the public entry point. It constructs an `AnalysisEngine`
from the supplied rules and delegates parsing and execution to it. With no rules,
valid source produces an empty tuple; PortabilityGuard currently ships no
detector implementation.

The future CLI will remain a thin adapter responsible for argument parsing,
rendering, and exit codes. It will call this public API instead of duplicating
analysis logic.

## Current package structure

The current core uses the following package structure:

```text
src/portabilityguard/
├── __init__.py          # Stable public package exports and metadata
├── api.py               # Public analysis entry points
├── engine.py            # Parse-once orchestration and rule execution
├── findings.py          # Normalized finding types
└── rules/
    └── __init__.py      # Source context and structural rule contract

tests/
├── test_api.py          # Public API behavior
├── test_engine.py       # Parse-once orchestration and safety properties
├── test_findings.py     # Finding immutability and validation
├── test_package.py      # Installed-package smoke test
└── test_rules.py        # Shared context contract
```

The dependency direction remains one-way: the API delegates to the engine, the
engine coordinates rules, and rules depend only on the shared context and
finding contracts.

## Code conventions

- Public modules, classes, functions, and methods use NumPy-style docstrings.
- Function and method signatures use type annotations. Internal data models are
  typed as well so rule contracts remain explicit.
- Public names are exported deliberately; implementation details remain private.
- Filesystem and process side effects stay at API or CLI boundaries.
- Tests describe observable behavior and remain independent of external services.
- Black owns formatting, Ruff owns linting and import ordering, and Pytest owns
  automated tests. Their shared configuration lives in `pyproject.toml`.

## Planned components

No portability detector, directory traversal, rule registry, output renderer,
or CLI entry point is implemented. Future detector modules should each own one
portability concern and follow the existing `Rule` protocol. The CLI should be
introduced only with its behavior, public contract, and tests.
