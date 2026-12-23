# Keystone 01: Vision und Abgrenzung

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

Status: Entwurf · 12.12.2026 · Löst WS-20 ab (Anforderungen A-1 bis A-6 sind hier aufgegangen)

## Problem

1. Zwischen Gate 1 und Umsetzung werden technische Entscheidungen, Schnittstellenänderungen und Sicherheitsannahmen nirgends festgehalten (WS-20 Problem).
2. ACTOR hat einen Architect-Agenten mit ADR-Export. Die ADRs bleiben aber im Umsetzungssystem, sind nicht freigegeben und nicht auffindbar.
3. Ein Auditor kann nicht beantworten: „Welche Entscheidung lag dieser Änderung zugrunde, und wer hat das Risiko akzeptiert?“ Der Nachweis kennt den Lückencode `THREAT_MODEL_MISSING`, aber niemand liefert die Daten.
4. ADRs halten eine Entscheidung fest, setzen sie aber nicht durch. Ohne Prüfung im Review veralten sie still.
5. Akzeptierte Risiken werden vergessen, weil nichts im Code an sie erinnert.

## Vorhandener Stand (geprüft 12.12.2026)

WS-20 ist weiter umgesetzt, als die Aufgabenliste zeigt:
- `sdlc-contracts` 2.1.0 enthält den Abschnitt `## Design` (Schema, Parser Java/Python, Formatbeschreibung 1.5).
- SpecLab rendert ihn (`FactorySpecMarkdownRenderer`).
- company-mcp kennt die Lücke `THREAT_MODEL_MISSING` (`EvidenceGaps`).
- `sdlc-plattform/scripts/adr-register.py` erzeugt das ADR-Register der Plattform.

Es fehlen: Dossier für größere Vorhaben, Bedrohungsmodell als prüfbare Datei, Freigabe G1a, Register über alle Repos, Prüfstand-Hinweise und ein Absender für die Bedrohungsmodell-Flags (A-14). Keystone baut darauf auf und ersetzt nur `adr-register.py`.

## Ziel

Jede Spec, die Architektur, Schnittstellen, Datenklassen ab `vertraulich` oder kritische Kriterien berührt, hat ein freigegebenes Design-Dossier mit ADRs und Bedrohungsmodell. Entscheidungen sind repoübergreifend auffindbar, werden im Review geprüft und fließen in den Nachweis. Akzeptierte Risiken haben ein Prüfdatum und melden sich, wenn es abläuft.

## Nutzer und Rollen

| Rolle | Tut |
|---|---|
| DEV-Lead / Architektur | schreibt oder prüft Dossier und ADRs, genehmigt den PR (G1a) |
| Security / Datenschutz | genehmigt, wenn das Bedrohungsmodell Pflicht ist; akzeptiert Risiken |
| Architect-Agent (ACTOR) | darf Entwürfe als PR vorschlagen, nie freigeben |
| Reviewer (Prüfstand) | bekommt Hinweise auf ADR-Verstöße |
| Auditor | liest Register und Nachweis |

## Abgrenzung

| Nachbar | Grenze |
|---|---|
| SpecLab | SpecLab setzt das Flag `design_relevant` und nennt Kriterien. Keystone schreibt keine Kriterien. Die frühere Idee, `## Design` vollständig in `factory-spec/v1` zu führen (WS-20 A-1), wird reduziert: Die Spec trägt nur `design_ref`, das Dossier lebt im Produkt-Repo. |
| ACTOR | ACTOR liest das Dossier als Kontext für Agenten und hält Aufgaben einer `design_relevant`-Spec bis `design.approved` zurück. |
| Prüfstand | Prüfstand führt die Prüfung aus (Hinweis bei verletzten oder abgelösten ADRs); Keystone liefert Register und Regeln. |
| Aegis | Keystone beschreibt Bedrohungen und Gegenmaßnahmen. Aegis prüft technisch (SAST, DAST) und nutzt das Bedrohungsmodell zur Auswahl der Prüfungen. |
| company-brain | company-brain indiziert Dossiers und ADRs als Wissen (lesend). Keystone ist die Quelle. |
| sdlc-plattform | Die Portfolio-ADRs (ADR-001 ff.) bleiben dort und werden im Register mitgeführt. |

## Recherche: Stand der Praxis

| Praxis / Werkzeug | Erkenntnis | Übernahme |
|---|---|---|
| ADRs im Repo, gleicher PR wie der Code (MADR, Nygard) | Ordner `docs/adr/`, eine Datei pro Entscheidung, Review wie Code | Ja, Format MADR 4 mit deutschen Überschriften |
| ADRs für KI-Agenten | Entscheidungen mit Begründung verkürzen Agentenläufe messbar (Preprint 2026, nicht begutachtet) | ACTOR-Agenten bekommen Dossier und ADRs als Kontext |
| ADRs setzen nichts durch | Prüfung neuer Änderungen gegen akzeptierte Entscheidungen nötig | Fitness-Funktionen und Prüfstand-Hinweis |
| C4-Modell, Structurizr DSL | Structurizr ist Referenzimplementierung von C4; Modell als Code, Diagramme abgeleitet | Ja, `docs/architecture/workspace.dsl` |
| arc42 | Gliederung für Architekturdoku; mit C4 kombinierbar (docToolchain) | Optional für große Produkte, nicht Pflicht |
| Threat Modeling as Code (OWASP Threat Dragon, pytm, `threats.yaml`) | Register (was, wer) im Repo, Begründung im ADR; akzeptierte Risiken brauchen ein Prüfdatum | Ja, `threats.yaml` mit STRIDE, LINDDUN light für personenbezogene Daten |
| Fitness Functions (Building Evolutionary Architectures), ArchUnit | Ausführbare Prüfung von Architektureigenschaften im Build | Vorlagen je Stack; Spring Modulith `verify()` zählt bereits als Fitness-Funktion |

Quellen: [Structurizr – as code](https://docs.structurizr.com/as-code), [docToolchain arc42+C4](https://github.com/docToolchain/arc42-c4-software-architecture-documentation-example), [InfoQ – Fitness functions](https://www.infoq.com/articles/fitness-functions-architecture/), [Thoughtworks Radar – ArchUnit](https://thoughtworks.com/radar/tools/archunit), [Recording threat model decisions](https://kindatechnical.com/threat-modeling/recording-threat-model-decisions.html), [Architecture Decision Records in the Age of AI](https://architecturecorner.substack.com/p/architecture-decision-records-in).

## Nicht-Ziele

- Kein Modellierungseditor, keine Datenbank, keine eigene Freigabe-Oberfläche (Freigabe = PR-Review).
- Keine vollständige Threat-Modeling-Methodik; bei hohem Risiko bleibt ein Security-Review mit Fachleuten nötig.
- Keine Pflicht für jede Spec (Formularmüdigkeit, WS-20 Risiken).
