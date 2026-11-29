"""Public entry points for Python source analysis."""

from collections.abc import Iterable

from portabilityguard.engine import AnalysisEngine
from portabilityguard.findings import Finding
from portabilityguard.rules import Rule


def analyze_source(
    source: str,
    *,
    filename: str = "<string>",
    rules: Iterable[Rule] = (),
) -> tuple[Finding, ...]:
    """Analyze Python source with explicitly supplied rules.

    Parameters
    ----------
    source
        Python source code to parse without executing it.
    filename
        Path or source label included in contexts and diagnostics.
    rules
        Independent rules to run against the shared syntax tree. PortabilityGuard
        currently provides no built-in detector rules.

    Returns
    -------
    tuple[Finding, ...]
        Deterministically ordered diagnostics returned by the rules.

    Raises
    ------
    AnalysisSyntaxError
        If `source` is not valid Python syntax.
    """
    return AnalysisEngine(rules).analyze(source, filename=filename)
