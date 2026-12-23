"""Vorlagen für neue ADRs, Dossiers und Bedrohungsmodelle."""

import re
from datetime import date
from pathlib import Path

from keystone.model import load

ADR = """---
status: vorgeschlagen
date: {today}
enforced_by: []
---

# {id}: {title}

## Kontext

Welches Problem erzwingt eine Entscheidung? Welche Randbedingungen gelten?

## Entscheidung

Was gilt ab jetzt, in einem Satz?

## Folgen

Was wird leichter, was wird schwerer?

## Alternativen

Was wurde geprüft, und warum nicht gewählt?
"""
DOSSIER = """---
design_ref: DES-{product}-{number}@1
spec_ref: {{ ref: {spec}, version: 1 }}
status: entwurf
adrs: []
interfaces: []
containers: []
data_classes: []
threat_model_required: true
---

# {title}

## Kontext

## Lösungsskizze

## Betroffene Schnittstellen

## Alternativen

## Risiken

Einträge stehen in `docs/design/threats.yaml`.
"""
THREATS = """- id: T-{product}-1
  design_ref: DES-{product}-{number}@1
  flow: "Client -> API"
  stride: Spoofing
  assumption: "Annahme ergänzen"
  status: offen
"""


def slug(text: str) -> str:
    plain = text.lower().translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"}))
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-")


def new_adr(root: Path, title: str, today: date) -> Path:
    repo = load(root)
    number = max((int(adr.id[4:]) for adr in repo.adrs), default=0) + 1
    folder = (root / repo.adrs[0].path).parent if repo.adrs else root / "docs/adr"
    path = folder / f"ADR-{number:03d}-{slug(title)}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(ADR.format(id=f"ADR-{number:03d}", title=title, today=today), encoding="utf-8", newline="\n")
    return path


def new_dossier(root: Path, title: str, product: str, spec: str) -> Path:
    folder = root / "docs/design"
    pattern = re.compile(rf"DES-{re.escape(product)}-(\d+)\.md")
    numbers = [int(m.group(1)) for p in folder.glob("DES-*.md") if (m := pattern.fullmatch(p.name))]
    number = max(numbers, default=0) + 1
    path = folder / f"DES-{product}-{number}.md"
    folder.mkdir(parents=True, exist_ok=True)
    values = {"product": product, "number": number, "spec": spec, "title": title}
    path.write_text(DOSSIER.format(**values), encoding="utf-8", newline="\n")
    threats = folder / "threats.yaml"
    if not threats.exists():
        threats.write_text(THREATS.format(**values), encoding="utf-8", newline="\n")
    return path
