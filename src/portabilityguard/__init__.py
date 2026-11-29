"""Public package metadata for PortabilityGuard."""

from typing import Final

from portabilityguard.api import analyze_source
from portabilityguard.engine import AnalysisSyntaxError
from portabilityguard.findings import Finding, Severity
from portabilityguard.rules import Rule, SourceContext

__version__: Final[str] = "0.1.0"

__all__ = [
    "AnalysisSyntaxError",
    "Finding",
    "Rule",
    "Severity",
    "SourceContext",
    "__version__",
    "analyze_source",
]
