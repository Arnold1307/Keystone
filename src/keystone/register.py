"""Register über mehrere Repos: JSON für Werkzeuge, eine HTML-Datei für Menschen."""

from datetime import date
from html import escape
from pathlib import Path

from keystone.checks import as_date, check
from keystone.model import load

STYLE = """
:root{color-scheme:light;--p:#0C5CAB;--t:#0F172A;--m:#475569;--b:#E2E8F0;--s:#F5F7FA}
*{box-sizing:border-box}body{margin:0;background:var(--s);color:var(--t);
font:16px/1.5 'IBM Plex Sans','Segoe UI',system-ui,sans-serif}
main{max-width:1100px;margin:0 auto;padding:32px 16px}h1{font-size:32px;margin:0 0 8px}h2{font-size:20px;margin:32px 0 8px}
p{color:var(--m);margin:0 0 16px}label{display:block;font-weight:600;margin-bottom:4px}
input{width:100%;max-width:420px;min-height:44px;padding:8px 12px;border:1px solid #7C899B;border-radius:8px;font:inherit}
.box{overflow-x:auto;background:#fff;border:1px solid var(--b);border-radius:8px}
table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:8px 12px;border-bottom:1px solid var(--b);vertical-align:top}
tr:last-child td{border-bottom:0}.accepted{color:#047857}.superseded,.rejected,.error{color:#B91C1C}
.proposed,.deferred,.warning{color:#92400E}:focus-visible{outline:3px solid var(--p);outline-offset:2px}
"""
SCRIPT = """
const field=document.getElementById('q');
field.addEventListener('input',()=>{const q=field.value.toLowerCase();
document.querySelectorAll('tbody tr').forEach(r=>{r.hidden=!r.textContent.toLowerCase().includes(q)})});
"""


def collect(paths: list[Path], today: date) -> dict:
    result = {"generated_on": today.isoformat(), "adrs": [], "dossiers": [], "risks": [], "findings": [],
              "repos_without_adr": []}
    for path in paths:
        repo, name = load(path), path.resolve().name
        if not repo.adrs:
            result["repos_without_adr"].append(name)
        used = {ref for dossier in repo.dossiers for ref in dossier.meta.get("adrs") or []}
        for adr in repo.adrs:
            result["adrs"].append({"repo": name, "id": adr.id, "title": adr.title, "status": adr.status,
                                   "status_text": adr.status_text, "successor": adr.successor,
                                   "path": adr.path, "referenced": adr.id in used})
        for dossier in repo.dossiers:
            keep = ("design_ref", "status", "adrs", "containers", "interfaces")
            result["dossiers"].append({"repo": name, "path": dossier.path,
                                       **{key: dossier.meta.get(key) for key in keep}})
        for entry in repo.threats:
            if entry.get("status") in ("offen", "akzeptiert"):
                review = as_date(entry.get("review_on"))
                result["risks"].append({
                    "repo": name, "id": entry.get("id"), "design_ref": entry.get("design_ref"),
                    "stride": entry.get("stride"), "status": entry["status"],
                    "review_on": review.isoformat() if review else None,
                    "expired": bool(review and review < today)})
        result["findings"] += [{"repo": name, **vars(finding)} for finding in check(repo, today)]
    return result


def _table(title: str, columns: dict[str, str], rows: list[dict], css: str | None = None) -> str:
    if not rows:
        return f"<h2>{escape(title)}</h2><p>Keine Einträge.</p>"
    head = "".join(f'<th scope="col">{escape(label)}</th>' for label in columns.values())
    body = ""
    for row in rows:
        cells = ""
        for key in columns:
            value = "" if row.get(key) is None else str(row[key])
            style = f' class="{escape(str(row.get(css) or ""))}"' if key in ("status_text", "level") else ""
            cells += f"<td{style}>{escape(value)}</td>"
        body += f"<tr>{cells}</tr>"
    return (f"<h2>{escape(title)} ({len(rows)})</h2><div class=box><table><thead><tr>{head}</tr></thead>"
            f"<tbody>{body}</tbody></table></div>")


def html(data: dict) -> str:
    expired = [risk for risk in data["risks"] if risk["expired"]]
    missing = ", ".join(data["repos_without_adr"]) or "keine"
    return f"""<!doctype html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Architekturregister</title>
<style>{STYLE}</style></head><body><main><h1>Architekturregister</h1>
<p>{len(data["adrs"])} Entscheidungen, {len(data["risks"])} offene oder akzeptierte Risiken, davon {len(expired)}
abgelaufen. Stand {data["generated_on"]}.</p>
<label for="q">Einträge filtern</label><input id="q" type="search">
{_table("Befunde", {"repo": "Repo", "level": "Art", "message": "Befund", "path": "Datei"}, data["findings"], "level")}
{_table("Risiken", {"repo": "Repo", "id": "Risiko", "stride": "Kategorie", "status": "Status", "review_on": "Prüfen bis"},
        data["risks"])}
{_table("Entscheidungen", {"repo": "Repo", "id": "ADR", "title": "Titel", "status_text": "Status"}, data["adrs"], "status")}
<h2>Repos ohne ADR-Ordner</h2><p>{escape(missing)}</p></main><script>{SCRIPT}</script></body></html>
"""
