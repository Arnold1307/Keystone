import json
from datetime import date

import pytest

from keystone import publish, register, scaffold
from keystone.checks import check, sarif
from keystone.cli import main
from keystone.model import classify, load

TODAY = date(2026, 12, 22)
DOSSIER = """---
design_ref: DES-shop-7@1
spec_ref: {{ ref: shop/storno, version: 3 }}
status: freigegeben
adrs: [{adrs}]
threat_model_required: {required}
---
# Storno
"""
RISK = """- id: T-shop-1
  design_ref: DES-shop-7@1
  stride: Repudiation
  status: akzeptiert
  accepted_by: sam
  review_on: {review}
"""


def write(root, path, text):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


@pytest.fixture
def repo(tmp_path):
    write(tmp_path, "docs/adr/ADR-012-zahlung.md", "# ADR-012: Zahlung\n\nStatus: Angenommen · 01.12.2026\n")
    write(tmp_path, "docs/design/DES-shop-7.md", DOSSIER.format(adrs="ADR-012", required="true"))
    write(tmp_path, "docs/design/threats.yaml", RISK.format(review="2027-06-30"))
    return tmp_path


def rules(root):
    return [finding.rule for finding in check(load(root), TODAY)]


def test_complete_design_has_no_findings(repo):
    assert rules(repo) == []


def test_ak1_missing_threat_model_is_reported_with_file_and_reference(repo):
    (repo / "docs/design/threats.yaml").unlink()
    [finding] = check(load(repo), TODAY)
    assert finding.rule == "THREAT_MODEL_MISSING"
    assert finding.path == "docs/design/DES-shop-7.md"
    assert "DES-shop-7@1" in finding.message


def test_threat_model_is_not_needed_when_the_dossier_says_so(repo):
    (repo / "docs/design/threats.yaml").unlink()
    write(repo, "docs/design/DES-shop-7.md", DOSSIER.format(adrs="ADR-012", required="false"))
    assert rules(repo) == []


def test_ak4_dossier_on_a_superseded_adr(repo):
    write(repo, "docs/adr/ADR-012-zahlung.md", "# ADR-012: Zahlung\n\nStatus: Abgelöst durch ADR-013\n")
    write(repo, "docs/adr/ADR-013-neu.md", "# ADR-013: Neu\n\nStatus: Angenommen\n")
    [finding] = check(load(repo), TODAY)
    assert finding.rule == "ADR_OUTDATED"
    assert "ADR-012" in finding.message and "ADR-013" in finding.message


@pytest.mark.parametrize("review, expected", [
    ("2026-12-21", ["RISK_EXPIRED"]),
    ("2026-12-22", ["RISK_REVIEW_DUE"]),
    ("2028-06-30", ["RISK_REVIEW_TOO_LATE"]),
    ("bald", ["RISK_WITHOUT_REVIEW"]),
])
def test_ak5_accepted_risks_expire(repo, review, expected):
    write(repo, "docs/design/threats.yaml", RISK.format(review=review))
    assert rules(repo) == expected


@pytest.mark.parametrize("text, expected", [
    ("Angenommen (ersetzt ADR-001)", "accepted"),
    ("Superseded by ADR-9", "superseded"),
    ("Zurückgestellt · 13.12.2026", "deferred"),
    ("mal sehen", None),
])
def test_the_first_status_word_counts(text, expected):
    assert classify(text) == expected


def test_status_as_madr_section_and_missing_enforcement(tmp_path):
    write(tmp_path, "docs/adr/0001-api.md", "---\nenforced_by: tests/arch.py\n---\n# API\n\n## Status\n\nAccepted\n")
    repo = load(tmp_path)
    assert repo.adrs[0].status == "accepted"
    assert rules(tmp_path) == ["ADR_ENFORCEMENT_MISSING"]


def test_broken_yaml_is_a_finding_not_a_crash(repo):
    write(repo, "docs/design/threats.yaml", "- id: [")
    assert "FILE_UNREADABLE" in rules(repo)


APPROVALS = [{"login": "ada", "group": "architektur", "at": "2026-12-20T10:00:00Z"},
             {"login": "sam", "group": "security", "at": "2026-12-20T11:00:00Z"}]


def test_ak2_no_event_without_security_approval(repo):
    with pytest.raises(publish.NotApproved, match="security"):
        publish.build(load(repo), "DES-shop-7@1", APPROVALS[:1], "dev", "a" * 40)


@pytest.mark.parametrize("login", ["dev", "DEV", "helper[bot]"])
def test_author_and_bots_do_not_count(repo, login):
    approvals = [APPROVALS[0], {**APPROVALS[1], "login": login}]
    with pytest.raises(publish.NotApproved):
        publish.build(load(repo), "DES-shop-7@1", approvals, "dev", "a" * 40)


def test_ak3_one_design_event_and_one_risk_event(repo):
    items = publish.build(load(repo), "DES-shop-7@1", APPROVALS, "dev", "a" * 40)
    assert [item["event_type"] for item in items] == ["design.approved", "risk.accepted"]
    assert items[0]["payload"]["adrs"][0]["id"] == "ADR-012"
    assert items[1]["payload"]["review_on"] == "2027-06-30"
    again = publish.build(load(repo), "DES-shop-7@1", APPROVALS, "dev", "a" * 40)
    assert [i["event_id"] for i in again] == [i["event_id"] for i in items]


def test_ak7_register_lists_repos_without_adrs(repo, tmp_path_factory):
    empty = tmp_path_factory.mktemp("leer")
    data = register.collect([repo, empty], TODAY)
    assert [adr["id"] for adr in data["adrs"]] == ["ADR-012"]
    assert data["repos_without_adr"] == [empty.name]


def test_register_escapes_titles(repo):
    write(repo, "docs/adr/ADR-014-x.md", "# ADR-014: <script>alert(1)</script>\n\nStatus: Angenommen\n")
    assert "<script>alert(1)" not in register.html(register.collect([repo], TODAY))


def test_templates_number_themselves_and_pass_the_check(repo):
    assert scaffold.new_adr(repo, "Größe & Maß", TODAY).name == "ADR-013-groesse-mass.md"
    assert scaffold.new_dossier(repo, "Retoure", "shop", "shop/retoure").name == "DES-shop-8.md"
    assert set(rules(repo)) == {"THREAT_MODEL_MISSING"}


def test_cli_exit_codes_and_sarif(repo, tmp_path):
    out = tmp_path / "k.sarif"
    assert main(["check", str(repo)]) == 0
    (repo / "docs/adr/ADR-012-zahlung.md").unlink()
    assert main(["check", str(repo), "--sarif", str(out)]) == 1
    assert json.loads(out.read_text(encoding="utf-8"))["runs"][0]["results"][0]["ruleId"] == "ADR_MISSING"
    assert main(["publish", "DES-shop-7@1", "--approvals", "fehlt.json", "--author", "x", "--commit", "y"]) == 2


def test_sarif_without_findings_is_valid():
    assert sarif([])["runs"][0]["results"] == []
