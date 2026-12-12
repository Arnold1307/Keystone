# Keystone – Architektur, Design und Bedrohungsmodell

> **Name:** Schlussstein im Bogen: hält Architektur und Design zusammen. (Arbeitstitel bis 12.12.2026: Bauplan)

> Status: **Entwurf** (Specs zur Freigabe, kein Code) · Phase 2 der SDLC-Kette · Angelegt 12.12.2026 · Herkunft: WS-20 · Entscheidung: `sdlc-plattform/adr/ADR-005-phasenprojekte.md`

## In einfachen Worten

SpecLab sagt, **was** gebaut werden soll. Keystone hält fest, **wie** es gebaut wird und welche Risiken bewusst in Kauf genommen werden. Das passiert nicht in einem Zeichenprogramm, sondern als Dateien im Repo des Produkts: ein Design-Dossier pro Spec, Architekturentscheidungen (ADRs), ein C4-Modell und ein kleines Bedrohungsmodell. Freigegeben wird per Pull-Request-Review durch Architektur und, wenn nötig, Security. Keystone prüft diese Dateien, baut daraus ein Register über alle Repos und meldet die Freigabe an die Kette.

**Beispiel:** Die Spec „Bestellung stornieren“ berührt die Zahlungs-Schnittstelle und ist in SpecLab als `design_relevant` markiert. Im Shop-Repo entsteht `docs/design/DES-shop-7.md` mit ADR-012 („Storno über Zahlungsanbieter-API statt manueller Gutschrift“) und zwei STRIDE-Zeilen. Eine Architektin und ein Security-Reviewer genehmigen den PR. Keystone meldet `design.approved`, ACTOR gibt die Aufgaben frei, und der Prüfstand weist später darauf hin, wenn ein Commit gegen ADR-012 verstößt.

## Was Keystone macht und was nicht

| Macht | Macht nicht |
|---|---|
| Konventionen für Design-Dossier, ADR (MADR), C4-Modell (Structurizr DSL), Bedrohungsmodell (`threats.yaml`) | Anforderungen und Akzeptanzkriterien (SpecLab) |
| CLI `keystone check` für CI: Format, Pflichtfelder, Verweise, abgelaufene Risiken | Modellierungseditor oder Zeichenwerkzeug |
| Register über alle Repos: ADRs, Dossiers, akzeptierte Risiken (statisches Portal) | Code-Wissen und Wiki (company-brain) |
| Design-Freigabe (G1a) erkennen und als `design.approved` / `risk.accepted` melden | Sicherheits-Scans (Aegis) |
| Vorlagen für Fitness-Funktionen (ArchUnit, import-linter, dependency-cruiser) | Portfolio-ADRs von sdlc-plattform verwalten (bleiben dort, werden nur mit indiziert) |

## Stellung in der Kette

```
SpecLab ──spec.approved (design_relevant)──► Keystone (Dossier im Produkt-Repo, PR-Review)
        ──design.approved──► ACTOR (Aufgaben frei) · Prüfstand (ADR-Prüfung) · company-mcp (Nachweis)
```

## Specs

| Datei | Inhalt |
|---|---|
| [specs/01-vision-und-abgrenzung.md](specs/01-vision-und-abgrenzung.md) | Problem, Ziel, Abgrenzung, Recherche |
| [specs/02-anforderungen.md](specs/02-anforderungen.md) | Anforderungen und Akzeptanzkriterien |
| [specs/03-schnittstellen-und-ereignisse.md](specs/03-schnittstellen-und-ereignisse.md) | Dateiformate, Vertrag `sdlc-design/v1`, Ereignisse |
| [specs/04-architektur-und-plan.md](specs/04-architektur-und-plan.md) | Aufbau, Werkzeuge, Meilensteine, Risiken |

## Geplanter Stack

Python 3.12 (CLI `keystone`, wie der Prüfstand), Structurizr CLI für C4-Validierung und Diagramm-Export, statisches Portal (HTML, wie `sdlc-plattform/site`), GitHub Action. Kein Server, keine Datenbank.

## Stand

Nur Specs. `sdlc-plattform/scripts/adr-register.py` (WS-20 T6) zieht in M1 hierher um.
