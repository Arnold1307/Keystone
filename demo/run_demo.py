"""Vorführung mit erfundenen Daten: ein Risiko läuft ab, der Check wird rot."""

import json
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from keystone.cli import main  # noqa: E402

OUT = ROOT / "out/demo"


def run(expected: int, *args) -> None:
    print("\n$ keystone", *args)
    code = main([str(arg) for arg in args])
    if code != expected:
        sys.exit(f"Erwartet war Exit-Code {expected}, erhalten {code}")


def risk(review: date) -> str:
    return f"""- id: T-shop-1
  design_ref: DES-shop-1@1
  stride: Repudiation
  assumption: Storno ohne Begründung
  status: akzeptiert
  accepted_by: sam@example.org
  review_on: {review}
"""


shutil.rmtree(OUT, ignore_errors=True)
repo = OUT / "shop"
repo.mkdir(parents=True)
today = date.today()
run(0, "adr", "Storno nur vor Versand", "--repo", repo)
run(0, "dossier", "Storno", "--product", "shop", "--spec", "shop/storno", "--repo", repo)
dossier = repo / "docs/design/DES-shop-1.md"
text = dossier.read_text(encoding="utf-8")
dossier.write_text(text.replace("adrs: []", "adrs: [ADR-001]").replace("entwurf", "freigegeben"), encoding="utf-8")
threats = repo / "docs/design/threats.yaml"

threats.write_text(risk(today + timedelta(days=200)), encoding="utf-8")
run(0, "check", repo)
approvals = OUT / "approvals.json"
people = [{"login": "ada", "group": "architektur", "at": "2026-12-20T10:00:00Z"}]
approvals.write_text(json.dumps(people), encoding="utf-8")
publish = ("publish", "DES-shop-1@1", "--repo", repo, "--approvals", approvals, "--author", "dev",
           "--commit", "a" * 40, "--events", OUT / "events.jsonl")
run(1, *publish)
people.append({"login": "sam", "group": "security", "at": "2026-12-20T11:00:00Z"})
approvals.write_text(json.dumps(people), encoding="utf-8")
run(0, *publish)

threats.write_text(risk(today - timedelta(days=1)), encoding="utf-8")
run(1, "check", repo)
run(0, "register", repo, "--out", OUT / "register")
print("\nDemo in Ordnung")
