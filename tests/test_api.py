import ast
from collections.abc import Iterable

from portabilityguard import Finding, Severity, SourceContext, analyze_source


class AssignmentRule:
    def analyze(self, tree: ast.AST, context: SourceContext) -> Iterable[Finding]:
        return (
            Finding(
                rule_id="demo-assignment",
                message="Assignment found",
                severity=Severity.INFO,
                path=context.path,
                line=node.lineno,
                column=node.col_offset,
            )
            for node in ast.walk(tree)
            if isinstance(node, ast.Assign)
        )


def test_public_api_uses_supplied_rules() -> None:
    findings = analyze_source(
        "answer = 42\n", filename="answer.py", rules=[AssignmentRule()]
    )

    assert findings == (
        Finding(
            rule_id="demo-assignment",
            message="Assignment found",
            severity=Severity.INFO,
            path="answer.py",
            line=1,
            column=0,
        ),
    )


def test_public_api_has_no_implicit_rules() -> None:
    assert analyze_source("print('hello')") == ()
