# Architecture

This document describes the intended architecture of PortabilityGuard. It is a
design target, not a description of features that are already implemented. The
current package contains metadata only; the analysis engine, rules, public API,
and command-line interface will be delivered separately.

## Design goals

PortabilityGuard should remain easy to extend without coupling individual rules
to orchestration or presentation concerns. The design favors deterministic
analysis, explicit types, small public interfaces, and unit-testable components.

## Planned analysis flow

```text
Python source
    |
    v
Parse each file once into an AST
    |
    v
Apply independent portability rules
    |
    v
Normalize and order findings
    |
    +------------------+
    |                  |
    v                  v
Python API          CLI output
```

### 1. Parse source once

The engine will read each source file and build one `ast.AST`. Parsing belongs
to the orchestration layer. Rules will receive the parsed tree and immutable
source context rather than reading or parsing the file themselves. Syntax and
I/O failures will be converted at the boundary into explicit analysis errors.

### 2. Apply independent rules

Each rule will inspect the shared AST without mutating it or depending on other
rules. A rule should own one clearly defined portability concern and expose a
small, typed contract. This separation will make rules independently testable
and allow the engine to select or compose them without special cases.

Rules must not print output, terminate the process, or parse source again. Their
only analysis result will be zero or more findings.

### 3. Normalize findings

Rule-specific observations will be converted into a stable finding model. A
finding is expected to contain at least a rule identifier, message, severity,
file path, and source location. The engine will validate and sort findings so
API and CLI consumers receive the same deterministic result.

### 4. Expose API and CLI

The Python API will be the primary interface to the engine. The future CLI will
be a thin adapter responsible for argument parsing, rendering, and exit codes;
it will call the public API rather than duplicating analysis logic. This keeps
the engine reusable by editors, build systems, and other Python applications.

## Intended package structure

Only `src/portabilityguard/__init__.py` exists today. The following tree shows
the intended direction and does not require placeholder modules before their
corresponding features are implemented.

```text
src/portabilityguard/
├── __init__.py          # Stable public package exports and metadata
├── api.py               # Public analysis entry points
├── engine.py            # Parse-once orchestration and rule execution
├── findings.py          # Normalized finding types
├── rules/
│   ├── __init__.py      # Rule contracts and supported rule registry
│   └── ...              # One focused module per portability concern
└── cli.py               # Thin adapter over the public API

tests/
├── test_package.py      # Package smoke test
├── unit/                # Engine, model, and individual rule tests
└── integration/         # End-to-end API and CLI behavior
```

Exact module names may evolve as concrete requirements are implemented. The
layer boundaries and one-way dependency direction should remain stable: CLI
and API depend on the engine, the engine coordinates rules, and rules depend
only on shared analysis contracts.

## Code conventions

- Public modules, classes, functions, and methods use NumPy-style docstrings.
- Function and method signatures use type annotations. Internal data models are
  typed as well so rule contracts remain explicit.
- Public names are exported deliberately; implementation details remain private.
- Filesystem and process side effects stay at API or CLI boundaries.
- Tests describe observable behavior and remain independent of external services.
- Black owns formatting, Ruff owns linting and import ordering, and Pytest owns
  automated tests. Their shared configuration lives in `pyproject.toml`.

## Out of scope for the foundation

No scanner, portability detector, rule registry, output renderer, or CLI entry
point is part of the initial project structure. These components should be
introduced only with their behavior, public contract, and tests.
