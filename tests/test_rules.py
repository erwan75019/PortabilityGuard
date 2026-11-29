from dataclasses import FrozenInstanceError

import pytest

from portabilityguard import SourceContext


def test_source_context_is_immutable() -> None:
    context = SourceContext(source="value = 1\n", path="example.py")

    with pytest.raises(FrozenInstanceError):
        context.path = "other.py"  # type: ignore[misc]
