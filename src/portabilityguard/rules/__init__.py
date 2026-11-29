"""Shared contracts for independent portability analysis rules."""

import ast
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol

from portabilityguard.findings import Finding


@dataclass(frozen=True, slots=True)
class SourceContext:
    """Provide immutable source information to an analysis rule.

    Parameters
    ----------
    source
        Original Python source text.
    path
        Path or source label supplied by the caller.
    """

    source: str
    path: str


class Rule(Protocol):
    """Structural contract implemented by every analysis rule."""

    def analyze(self, tree: ast.AST, context: SourceContext) -> Iterable[Finding]:
        """Inspect an existing syntax tree and return findings.

        Parameters
        ----------
        tree
            Syntax tree parsed once by the analysis engine.
        context
            Immutable source text and path associated with the tree.

        Returns
        -------
        collections.abc.Iterable[Finding]
            Zero or more normalized diagnostics.
        """
        ...
