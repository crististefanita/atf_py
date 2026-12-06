"""Explicit native proof selection for the shared Git test-change gate."""

import os

import pytest

from atf_py.core import project_root
from atf_py.governance import run_test_changes


def test_accepts_reviewed_test_changes(record_testsuite_property):
    stamp = os.environ["ATF_CHANGE_PROOF"]
    base = os.environ["ATF_CHANGE_BASE"]
    archive = os.environ.get("ATF_CHANGE_ARCHIVE", "-")
    record_testsuite_property("atf.governance.testChanges.runStamp", stamp)
    result = run_test_changes(project_root(), "check", base, archive)
    if result.returncode:
        assert result.returncode == 1, "A rejected change must exit with status 1."
        assert result.stdout == "", "A rejected change must leave stdout empty."
        pytest.fail(result.stderr.strip(), pytrace=False)
    assert result.stderr == "", "An accepted change must leave stderr empty."
    assert result.stdout.strip() == "TEST-CHANGE-ACCEPTED"
