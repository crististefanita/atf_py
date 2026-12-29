"""Compare the original Practice Shop evidence from both browser engines offline."""

import json
import re
from xml.etree import ElementTree

import pytest

from atf_py.core import project_root
from atf_py.governance import (
    PYTEST_RUN_ID,
    shop_parity,
    verify_pytest_run_id,
    verify_shop_cohort,
)
from atf_py.reporting import sha256
from atf_py.shop import SCENARIOS


def test_source_qualified_cohort_rejects_an_unrelated_producing_revision():
    directory = project_root() / "artifacts/reports/shop-pliers-current-source-20261209"
    manifest = json.loads((directory / "manifest.json").read_bytes())
    manifest["sourceRevision"] = "0" * 40
    with pytest.raises(ValueError, match="source, release or pytest outcomes differ"):
        verify_shop_cohort(directory, manifest)


@pytest.mark.parametrize(
    "cohort",
    [
        "shop",
        "shop-pliers-20261209",
        "shop-pliers-current-source-20261209",
        "shop-configured-product",
    ],
)
def test_retained_shop_reports_match_across_engines(cohort):
    expected = {
        (scenario.identity.test_class, scenario.identity.method): scenario.policy
        for scenario in SCENARIOS
    }
    directory = project_root() / "artifacts/reports" / cohort
    if cohort == "shop-pliers-20261209":
        manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        revision = manifest["sourceRevision"]
        assert manifest["schemaVersion"] == 1 and re.fullmatch(
            r"[a-f0-9]{40}", revision
        )
        assert sorted(run["name"] for run in manifest["engines"]) == [
            "playwright",
            "selenium",
        ]
        names = {
            "audit.json",
            "extent-report.html",
            "native.json",
            "pytest.xml",
            "qualification-inputs.json",
        }
        for run in manifest["engines"]:
            folder = directory / run["name"]
            assert (
                folder.is_dir() and not folder.is_symlink() and not folder.is_junction()
            )
            assert run["passed"] == len(expected)
            assert run["caseMethods"] == [method for _, method in expected]
            assert (
                run["files"].keys() == names == {path.name for path in folder.iterdir()}
            )
            assert all(
                path.is_file() and not path.is_symlink() for path in folder.iterdir()
            )
            assert {name: sha256(folder / name) for name in names} == run["files"]
            inputs = json.loads(
                (folder / "qualification-inputs.json").read_text(encoding="utf-8")
            )
            assert (
                inputs["engine"] == run["name"] and inputs["sourceRevision"] == revision
            )
    folders = (
        verify_shop_cohort(directory)
        if cohort in {"shop-pliers-current-source-20261209", "shop-configured-product"}
        else (directory / "playwright", directory / "selenium")
    )
    shop_parity.compare_shop_runs(*folders)


def test_pair_refuses_changed_expectation_after_individual_admission(monkeypatch):
    directory = project_root() / "artifacts/reports/shop-configured-product"
    folders = verify_shop_cohort(directory)
    original = shop_parity.match_run

    def altered(folder, native):
        audit = original(folder, native)
        if native["engine"] == "selenium":
            comparison = next(
                row
                for event in audit["cases"][0]["events"]
                for row in event["comparisons"]
            )
            comparison["expected"] += " changed"
        return audit

    monkeypatch.setattr(shop_parity, "match_run", altered)
    with pytest.raises(ValueError, match="ordered business evidence differs"):
        shop_parity.compare_shop_runs(*folders)


@pytest.mark.parametrize(
    "name", ["Rendered · navigation", "Catalog home structure · Rendered · navigation"]
)
def test_rendered_evidence_accepts_different_positive_browser_measurements(name):
    playwright = {
        "name": name,
        "expected": "count >= 1 and area > 0",
        "actual": "count=1; area=1440x81",
    }
    selenium = {**playwright, "actual": "count=1; area=1425x81"}

    assert shop_parity._comparison_values(playwright) == shop_parity._comparison_values(
        selenium
    )
    assert playwright["actual"] == "count=1; area=1440x81"
    assert selenium["actual"] == "count=1; area=1425x81"


@pytest.mark.parametrize(
    "actual", ["count=0; area=1440x81", "count=1; area=0x81", "count=1; area=1440x0"]
)
def test_rendered_evidence_refuses_a_nonpositive_measurement(actual):
    row = {
        "name": "Rendered · navigation",
        "expected": "count >= 1 and area > 0",
        "actual": actual,
    }

    with pytest.raises(ValueError, match="expected a positive measured area"):
        shop_parity._comparison_values(row)


@pytest.mark.parametrize(
    ("version", "markers", "accepted"),
    [
        (2, [], True),
        (3, [], False),
        (3, ["own"], True),
        (3, ["foreign"], False),
        (3, ["own", "own"], False),
    ],
)
def test_pytest_xml_must_carry_the_same_run_identity(version, markers, accepted):
    suite = ElementTree.Element("testsuite")
    properties = ElementTree.SubElement(suite, "properties")
    for marker in markers:
        ElementTree.SubElement(properties, "property", name=PYTEST_RUN_ID, value=marker)
    native = {"schemaVersion": version, "runId": "own"}
    if accepted:
        verify_pytest_run_id([suite], native)
    else:
        with pytest.raises(ValueError, match="REPORT-PYTEST-XML"):
            verify_pytest_run_id([suite], native)
