"""Regeln für `keystone check`. Reine Dateiprüfung, offline und ohne Nebenwirkung."""

import re
from dataclasses import dataclass
from datetime import date, timedelta

from keystone.model import Repo, normal_id

STRIDE = {"Spoofing", "Tampering", "Repudiation", "Information Disclosure", "Denial of Service",
          "Elevation of Privilege"}
THREAT_STATUS = {"mitigiert", "akzeptiert", "offen"}
DOSSIER_STATUS = {"entwurf", "in_review", "freigegeben", "ersetzt"}
DESIGN_REF = re.compile(r"DES-[a-z0-9-]+-\d+@\d+")
MAX_ACCEPTANCE = timedelta(days=366)


@dataclass(frozen=True)
class Finding:
    rule: str
    path: str
    message: str
    level: str = "error"


def as_date(value) -> date | None:
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value))
    except ValueError:
        return None


def _adrs(repo: Repo):
    seen: dict[str, str] = {}
    for adr in repo.adrs:
        if adr.id in seen:
            yield Finding("ADR_DUPLICATE_ID", adr.path, f"{adr.id} gibt es schon in {seen[adr.id]}")
        seen.setdefault(adr.id, adr.path)
        if adr.status is None:
            shown = adr.status_text or "fehlt"
            yield Finding("ADR_STATUS_UNKNOWN", adr.path, f"{adr.id}: Status nicht erkannt ({shown[:60]})")
        if adr.status == "superseded" and not adr.successor:
            yield Finding("ADR_NO_SUCCESSOR", adr.path, f"{adr.id} ist abgelöst, nennt aber keinen Nachfolger")
        elif adr.successor and not repo.adr(adr.successor):
            yield Finding("ADR_SUCCESSOR_MISSING", adr.path, f"{adr.id} verweist auf {adr.successor}, das fehlt")
        for test in adr.enforced_by:
            if not (repo.root / test).is_file():
                yield Finding("ADR_ENFORCEMENT_MISSING", adr.path, f"{adr.id}: Prüfung {test} gibt es nicht")


def _dossiers(repo: Repo):
    covered = {entry.get("design_ref") for entry in repo.threats}
    for dossier in repo.dossiers:
        meta, ref = dossier.meta, str(dossier.meta.get("design_ref", ""))
        if not DESIGN_REF.fullmatch(ref):
            yield Finding("DOSSIER_REF_INVALID", dossier.path, "design_ref muss DES-<produkt>-<nr>@<version> sein")
        if meta.get("status") not in DOSSIER_STATUS:
            yield Finding("DOSSIER_STATUS_INVALID", dossier.path,
                          f"{ref}: status muss einer sein von {', '.join(sorted(DOSSIER_STATUS))}")
        spec = meta.get("spec_ref")
        if not isinstance(spec, dict) or not spec.get("ref") or not spec.get("version"):
            yield Finding("DOSSIER_SPEC_MISSING", dossier.path, f"{ref}: spec_ref braucht ref und version")
        for name in meta.get("adrs") or []:
            adr = repo.adr(name)
            if adr is None:
                yield Finding("ADR_MISSING", dossier.path, f"{ref} verweist auf {name}, das fehlt")
            elif adr.status in ("superseded", "rejected"):
                yield Finding("ADR_OUTDATED", dossier.path,
                              f"{ref} beruht auf {normal_id(name)} ({adr.status_text})")
        if meta.get("threat_model_required") is True and ref not in covered:
            yield Finding("THREAT_MODEL_MISSING", dossier.path, f"{ref} braucht Einträge in {repo.threats_path}")


def _threats(repo: Repo, today: date, warn_days: int):
    known = {dossier.meta.get("design_ref") for dossier in repo.dossiers}
    seen = set()
    for entry in repo.threats:
        name = entry.get("id") or "ohne id"

        def finding(rule, message, level="error"):
            return Finding(rule, repo.threats_path, f"{name}: {message}", level)

        if not entry.get("id") or name in seen:
            yield finding("THREAT_ID_INVALID", "id fehlt oder ist doppelt")
        seen.add(name)
        if entry.get("design_ref") not in known:
            yield finding("THREAT_DESIGN_MISSING", f"Dossier {entry.get('design_ref')} gibt es nicht")
        if entry.get("stride") not in STRIDE:
            yield finding("THREAT_STRIDE_INVALID", f"stride {entry.get('stride')!r} ist keine STRIDE-Kategorie")
        status = entry.get("status")
        if status not in THREAT_STATUS:
            yield finding("THREAT_STATUS_INVALID", f"status {status!r} ist unbekannt")
        if status == "mitigiert" and not entry.get("mitigation"):
            yield finding("THREAT_MITIGATION_MISSING", "mitigiert ohne Gegenmaßnahme")
        if status == "akzeptiert":
            review = as_date(entry.get("review_on"))
            if not entry.get("accepted_by"):
                yield finding("RISK_WITHOUT_OWNER", "akzeptiert, aber accepted_by fehlt")
            if review is None:
                yield finding("RISK_WITHOUT_REVIEW", "akzeptiert, aber review_on fehlt")
            elif review < today:
                yield finding("RISK_EXPIRED", f"Akzeptanz ist am {review} abgelaufen")
            elif review > today + MAX_ACCEPTANCE:
                yield finding("RISK_REVIEW_TOO_LATE", f"review_on {review} liegt mehr als 12 Monate voraus")
            elif review <= today + timedelta(days=warn_days):
                yield finding("RISK_REVIEW_DUE", f"Akzeptanz läuft am {review} ab", "warning")


def check(repo: Repo, today: date, warn_days: int = 30) -> list[Finding]:
    unreadable = [Finding("FILE_UNREADABLE", path, message) for path, message in repo.unreadable]
    return [*unreadable, *_adrs(repo), *_dossiers(repo), *_threats(repo, today, warn_days)]


def sarif(findings: list[Finding]) -> dict:
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {"driver": {"name": "keystone",
                                "rules": [{"id": rule} for rule in sorted({f.rule for f in findings})]}},
            "results": [{
                "ruleId": f.rule, "level": f.level, "message": {"text": f.message},
                "locations": [{"physicalLocation": {"artifactLocation": {"uri": f.path}}}],
            } for f in findings],
        }],
    }
