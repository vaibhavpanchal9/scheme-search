"""The first test: the package can be imported, on the Mac and in CI."""

import re

import schemesearch


def test_package_imports_and_has_a_version():
    assert re.fullmatch(r"\d+\.\d+\.\d+", schemesearch.__version__)
