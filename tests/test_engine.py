import ast
from collections.abc import Iterable
from pathlib import Path
from unittest.mock import patch

import pytest

from portabilityguard import (
    AnalysisSyntaxError,
    Finding,
    Severity,
    SourceContext,
)
from portabilityguard.engine import AnalysisEngine


class RecordingRule:
    def __init__(self, findings: Iterable[Finding] = ()) -> None:
        self.findings = tuple(findings)
        self.trees: list[ast.AST] = []
        self.contexts: list[SourceContext] = []

    def analyze(self, tree: ast.AST, context: SourceContext) -> Iterable[Finding]:
        self.trees.append(tree)
        self.contexts.append(context)
        return self.findings


class ReturnStatementRule:
    def analyze(self, tree: ast.AST, context: SourceContext) -> Iterable[Finding]:
        return (
            Finding(
                rule_id="demo-return",
                message="Return statement found",
                severity=Severity.INFO,
                path=context.path,
                line=node.lineno,
                column=node.col_offset,
            )
            for node in ast.walk(tree)
            if isinstance(node, ast.Return)
        )


def make_finding(
    rule_id: str,
    *,
    path: str = "example.py",
    line: int = 1,
    column: int = 0,
    message: str = "Demonstration finding",
) -> Finding:
    return Finding(
        rule_id=rule_id,
        message=message,
        severity=Severity.WARNING,
        path=path,
        line=line,
        column=column,
    )


def test_engine_analyzes_valid_multiline_source() -> None:
    source = "\n\ndef example():\n    return 1\n"

    findings = AnalysisEngine([ReturnStatementRule()]).analyze(
        source, filename="sample.py"
    )

    assert findings == (
        Finding(
            rule_id="demo-return",
            message="Return statement found",
            severity=Severity.INFO,
            path="sample.py",
            line=4,
            column=4,
        ),
    )


def test_engine_analyzes_empty_source() -> None:
    rule = RecordingRule()

    assert AnalysisEngine([rule]).analyze("") == ()
    assert isinstance(rule.trees[0], ast.Module)


def test_engine_reports_syntax_errors_with_source_location() -> None:
    with pytest.raises(AnalysisSyntaxError) as error:
        AnalysisEngine().analyze("def broken(:\n    pass\n", filename="broken.py")

    assert error.value.path == "broken.py"
    assert error.value.line == 1
    assert error.value.column >= 0
    assert error.value.message
    assert "broken.py:1:" in str(error.value)


def test_engine_parses_once_and_shares_the_ast_between_rules() -> None:
    first_rule = RecordingRule([make_finding("first")])
    second_rule = RecordingRule([make_finding("second")])
    real_parse = ast.parse

    with patch("portabilityguard.engine.ast.parse", wraps=real_parse) as parse_mock:
        findings = AnalysisEngine([first_rule, second_rule]).analyze("value = 1")

    assert parse_mock.call_count == 1
    assert first_rule.trees[0] is second_rule.trees[0]
    assert first_rule.contexts[0] is second_rule.contexts[0]
    assert {finding.rule_id for finding in findings} == {"first", "second"}


def test_engine_orders_findings_independently_of_rule_order() -> None:
    first_rule = RecordingRule(
        [
            make_finding("z-rule", path="a.py", line=1, column=4),
            make_finding("b-rule", path="a.py", line=1, column=2),
            make_finding("z-rule", path="b.py", line=1, column=0),
        ]
    )
    second_rule = RecordingRule(
        [
            make_finding("a-rule", path="a.py", line=1, column=2),
            make_finding("a-rule", path="a.py", line=2, column=0),
        ]
    )

    forward = AnalysisEngine([first_rule, second_rule]).analyze("value = 1")
    reverse = AnalysisEngine([second_rule, first_rule]).analyze("value = 1")

    assert forward == reverse
    assert [(item.path, item.line, item.column, item.rule_id) for item in forward] == [
        ("a.py", 1, 2, "a-rule"),
        ("a.py", 1, 2, "b-rule"),
        ("a.py", 1, 4, "z-rule"),
        ("a.py", 2, 0, "a-rule"),
        ("b.py", 1, 0, "z-rule"),
    ]


def test_engine_never_executes_analyzed_source(tmp_path: Path) -> None:
    marker = tmp_path / "executed"
    source = (
        "from pathlib import Path\n" f"Path({str(marker)!r}).write_text('executed')\n"
    )

    assert AnalysisEngine().analyze(source) == ()
    assert not marker.exists()
