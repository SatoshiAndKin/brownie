import subprocess
import sys

import pytest


@pytest.mark.parametrize(
    "release, expected",
    [
        ("0.1.0b16", "0.1.0-beta.16"),
        ("0.1.0Beta17", "0.1.0-beta.17"),
        ("0.4.0a2", "0.4.0-alpha.2"),
        ("0.4.0rc1", "0.4.0-rc.1"),
    ],
)
def test_vyper_pragma_selects_installed_prerelease(tmp_path, release, expected):
    # Keep Brownie's compiled version cache isolated from the rest of the suite.
    (tmp_path / f"vyper-{release}").touch()
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            """
import os
import sys
from importlib.machinery import ExtensionFileLoader
from pathlib import Path
from unittest.mock import patch

import vvm

from brownie.project.compiler import vyper

assert isinstance(vyper.__loader__, ExtensionFileLoader)
os.environ["VVM_BINARY_PATH"] = str(Path.cwd())
release, expected = sys.argv[1:]
with patch.object(vvm.install, "_get_releases", return_value=[]):
    assert vyper.find_vyper_versions({"Test.vy": f"# @version {release}"}) == {
        expected: ["Test.vy"]
    }
""",
            release,
            expected,
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stderr
