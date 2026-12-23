"""Baut design.approved und risk.accepted, wenn die nötigen Menschen zugestimmt haben."""

from keystone import events
from keystone.checks import as_date
from keystone.model import Dossier, Repo


class NotApproved(ValueError):
    """Dem Dossier fehlt eine Pflichtfreigabe."""


def required_groups(dossier: Dossier) -> set[str]:
    return {"architektur"} | ({"security"} if dossier.meta.get("threat_model_required") is True else set())


def human_approvals(approvals: list[dict], author: str) -> list[dict]:
    """Autor und Dienstkonten zählen nicht."""
    return [a for a in approvals
            if a.get("login") and a["login"].lower() != author.lower()
            and not a["login"].endswith("[bot]") and a.get("type", "User") == "User"]


def build(repo: Repo, design_ref: str, approvals: list[dict], author: str, commit: str) -> list[dict]:
    dossier = next((d for d in repo.dossiers if d.meta.get("design_ref") == design_ref), None)
    if dossier is None:
        raise NotApproved(f"Dossier {design_ref} gibt es nicht")
    if dossier.meta.get("status") != "freigegeben":
        raise NotApproved(f"{design_ref} hat den Status {dossier.meta.get('status')}, nicht freigegeben")
    valid = human_approvals(approvals, author)
    missing = required_groups(dossier) - {a.get("group") for a in valid}
    if missing:
        raise NotApproved(f"{design_ref}: Freigabe fehlt von {', '.join(sorted(missing))}")

    entries = [t for t in repo.threats if t.get("design_ref") == design_ref]
    accepted = [{"id": t["id"], "stride": t.get("stride"), "accepted_by": t.get("accepted_by"),
                 "review_on": str(as_date(t.get("review_on")))}
                for t in entries if t.get("status") == "akzeptiert"]
    adrs = [repo.adr(name) for name in dossier.meta.get("adrs") or []]
    meta = dossier.meta
    approved = events.build("design.approved", {
        "design_ref": design_ref,
        "spec_ref": meta["spec_ref"],
        "adrs": [{"id": a.id, "title": a.title, "status": a.status} for a in adrs if a],
        "interfaces": meta.get("interfaces") or [],
        "containers": meta.get("containers") or [],
        "data_classes": meta.get("data_classes") or [],
        "threat_model": {"required": meta.get("threat_model_required") is True, "present": bool(entries),
                         "entries_total": len(entries), "accepted": accepted},
        "approvals": [{"login": a["login"], "group": a["group"], "at": a["at"]} for a in valid],
        "source": {"repo": repo.root.resolve().name, "commit": commit, "path": dossier.path},
    }, key=f"{design_ref}|{commit}")
    risks = [events.build("risk.accepted", {"design_ref": design_ref, **risk}, key=f"{design_ref}|{risk['id']}")
             for risk in accepted]
    return [approved, *risks]
