"""Parse Python source and coordinate independent analysis rules."""

import ast
from collections.abc import Iterable

from portabilityguard.findings import Finding
from portabilityguard.rules import Rule, SourceContext


class AnalysisSyntaxError(Exception):
    """Report invalid Python source with a normalized location.

    Attributes
    ----------
    message
        Parser error without a traceback.
    path
        Path or source label supplied by the caller.
    line
        One-based line containing the syntax error.
    column
        Zero-based column containing the syntax error.
    """

    def __init__(self, message: str, *, path: str, line: int, column: int) -> None:
        self.message = message
        self.path = path
        self.line = line
        self.column = column
        super().__init__(f"{path}:{line}:{column}: {message}")


class AnalysisEngine:
    """Analyze Python source with a fixed collection of independent rules.

    Parameters
    ----------
    rules
        Rules to apply to each syntax tree. The iterable is materialized once
        when the engine is created.
    """

    def __init__(self, rules: Iterable[Rule] = ()) -> None:
        self._rules = tuple(rules)

    def analyze(
        self, source: str, *, filename: str = "<string>"
    ) -> tuple[Finding, ...]:
        """Parse and analyze one Python source string.

        Parameters
        ----------
        source
            Python source code to parse without executing it.
        filename
            Path or source label used in contexts and syntax errors.

        Returns
        -------
        tuple[Finding, ...]
            Findings ordered by path, line, column, and rule identifier.

        Raises
        ------
        AnalysisSyntaxError
            If `source` is not valid Python syntax.
        """
        try:
            tree = ast.parse(source, filename=filename, mode="exec")
        except SyntaxError as error:
            line = error.lineno if error.lineno is not None else 1
            column = error.offset - 1 if error.offset is not None else 0
            raise AnalysisSyntaxError(
                error.msg,
                path=filename,
                line=line,
                column=max(column, 0),
            ) from error

        context = SourceContext(source=source, path=filename)
        findings = [
            finding for rule in self._rules for finding in rule.analyze(tree, context)
        ]
        return tuple(sorted(findings, key=_finding_sort_key))


def _finding_sort_key(finding: Finding) -> tuple[str, int, int, str, str, str]:
    return (
        finding.path,
        finding.line,
        finding.column,
        finding.rule_id,
        finding.severity.value,
        finding.message,
    )
