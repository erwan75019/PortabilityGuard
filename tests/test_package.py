from importlib.metadata import version

import portabilityguard


def test_package_import() -> None:
    assert portabilityguard.__version__ == version("portabilityguard")
