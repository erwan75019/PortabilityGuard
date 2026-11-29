"""Normalized findings produced by portability analysis rules."""

from dataclasses import dataclass
from enum import Enum


class Severity(str, Enum):
    """Severity levels available to analysis rules."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


@dataclass(frozen=True, slots=True)
class Finding:
    """Represent one normalized source diagnostic.

    Parameters
    ----------
    rule_id
        Stable identifier of the rule that produced the diagnostic.
    message
        Human-readable explanation of the portability concern.
    severity
        Importance assigned to the diagnostic.
    path
        Path or source label supplied for analysis.
    line
        One-based source line number.
    column
        Zero-based source column number, matching Python AST offsets.
    """

    rule_id: str
    message: str
    severity: Severity
    path: str
    line: int
    column: int

    def __post_init__(self) -> None:
        """Validate normalized diagnostic data."""
        if not self.rule_id.strip():
            raise ValueError("rule_id must not be empty")
        if not self.message.strip():
            raise ValueError("message must not be empty")
        if not isinstance(self.severity, Severity):
            raise TypeError("severity must be a Severity value")
        if not self.path.strip():
            raise ValueError("path must not be empty")
        if self.line < 1:
            raise ValueError("line must be one-based and greater than zero")
        if self.column < 0:
            raise ValueError("column must be zero or greater")
