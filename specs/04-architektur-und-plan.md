# Keystone 04: Architektur und Umsetzungsplan

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

Status: Entwurf · 12.12.2026

[Übersicht des geplanten Designflusses](../docs/overview.svg)

## Bauen oder einbinden

| Baustein | Entscheidung | Begründung |
|---|---|---|
| ADR-Format | MADR übernehmen | verbreitet, Markdown, Werkzeuge vorhanden |
| C4 | Structurizr DSL + Structurizr CLI (validate, export PlantUML/Mermaid) einbinden | Referenzimplementierung von C4 |
| Bedrohungsmodell | Eigenes schlankes `threats.yaml`-Schema; Export nach OWASP Threat Dragon (M3, optional) | Threat Dragon ist ein Zeichenwerkzeug; wir brauchen ein prüfbares Register |
| Fitness-Funktionen | ArchUnit, Spring Modulith, import-linter, dependency-cruiser einbinden | vorhanden und in CI lauffähig |
| Register-Portal | Eigenbau, statisches HTML (Muster `sdlc-plattform/site/build.py`) | keine Laufzeit, kein Server |
| Freigabe | Git-Host-PR-Review + CODEOWNERS | Vier-Augen und Identität sind schon da, keine zweite Freigabe-UI |
| Backstage TechDocs / Catalog | nicht jetzt | eigener Katalog in sdlc-plattform; Backstage wäre ein neues Großsystem |

## Aufbau

```
keystone/
  src/keystone/
    cli.py            # keystone check | register | publish | scaffold
    schema/           # JSON-Schemas Front-Matter, threats.yaml
    checks/           # adr.py, dossier.py, threats.py, dsl.py (ruft structurizr-cli)
    register/         # Sammeln über catalog.yaml, Portal-Generator, register.json
    publish/          # Git-Host-API (Genehmigungen), sdlc-event/v1 Sender
  action.yml          # GitHub Action: check auf PR, publish nach Merge
  templates/          # Dossier, ADR, threats.yaml, workspace.dsl, CODEOWNERS, Fitness-Funktionen
  tests/
```

- **`keystone check`** ist reine Dateiprüfung (offline, deterministisch).
- **`keystone publish`** läuft nur nach Merge auf `main`: liest Genehmigungen, baut `sdlc-design/v1`, sendet Ereignisse. Idempotent über `event_id = uuid5(design_ref + commit)`.
- **`keystone register`** läuft nachts in sdlc-plattform oder im Keystone-Repo und veröffentlicht Portal und `register.json`.

## Meilensteine

| M | Inhalt | Fertig, wenn |
|---|---|---|
| M0 | Specs frei, Repo, Foundry-Pipeline, Vorlagen | `keystone scaffold` legt Ordner und Vorlagen in einem Test-Repo an |
| M1 | `check` (Dossier, ADR, threats), `register` (ersetzt `adr-register.py`) | AK-1, AK-5, AK-7 grün; sdlc-plattform-Register wird aus Keystone erzeugt |
| M2 | `publish` mit Genehmigungsprüfung, Ereignisse, `sdlc-design/v1` in sdlc-contracts | AK-2, AK-3 grün gegen lokalen company-mcp |
| M3 | Prüfstand-Regeln über `register.json`, SpecLab-Flag, ACTOR-Sperre, Erinnerungen | AK-4, AK-6 grün; Golden Path enthält Schritt „Design“ |

## Abhängigkeiten

- sdlc-contracts: `sdlc-design/v1`, Fixtures `design.approved`, `risk.accepted`, Lückencode `DESIGN_NOT_APPROVED`.
- SpecLab: `design_relevant`, `design_ref`. ACTOR: Sperre und Kontext. Prüfstand: Regel A-10.
- company-mcp: Ereignis-Feed (für `spec.approved`-Auslöser, M3), Nachweis-Erweiterung.

## Risiken

| Risiko | Gegenmaßnahme |
|---|---|
| Formularmüdigkeit | Pflicht nur bei `design_relevant`; Vorlage mit KI-Vorschlag aus Spec und C4-Modell |
| Dossiers veralten nach dem Merge | Dossier gilt für eine Spec-Version; neue Version verlangt Revision; Register zeigt „Spec neuer als Dossier“ |
| GitLab statt GitHub | Genehmigungsabfrage hinter Schnittstelle `ApprovalSource`; GitLab-Adapter in M3 (Prüfstand kann GitLab bereits) |
| Agent setzt `status: freigegeben` | Zählt nur mit menschlichen Pflicht-Genehmigungen (A-7); Dienstkonten sind keine Reviewer |
