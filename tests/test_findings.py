from dataclasses import FrozenInstanceError

import pytest

from portabilityguard import Finding, Severity


def test_finding_is_immutable() -> None:
    finding = Finding(
        rule_id="demo-rule",
        message="Demonstration finding",
        severity=Severity.WARNING,
        path="example.py",
        line=3,
        column=4,
    )

    assert finding.severity.value == "warning"
    with pytest.raises(FrozenInstanceError):
        finding.line = 5  # type: ignore[misc]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("rule_id", ""),
        ("message", ""),
        ("path", ""),
        ("line", 0),
        ("column", -1),
    ],
)
def test_finding_rejects_invalid_values(field: str, value: object) -> None:
    values: dict[str, object] = {
        "rule_id": "demo-rule",
        "message": "Demonstration finding",
        "severity": Severity.WARNING,
        "path": "example.py",
        "line": 1,
        "column": 0,
    }
    values[field] = value

    with pytest.raises(ValueError):
        Finding(**values)  # type: ignore[arg-type]


def test_finding_requires_a_severity_value() -> None:
    with pytest.raises(TypeError):
        Finding(
            rule_id="demo-rule",
            message="Demonstration finding",
            severity="warning",  # type: ignore[arg-type]
            path="example.py",
            line=1,
            column=0,
        )
