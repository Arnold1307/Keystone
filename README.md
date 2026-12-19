# Keystone – Architektur, Design und Bedrohungsmodell

> **Status: Entwurf.** Die Specs warten auf Freigabe; dieses Repository enthält noch keinen Code. Keystone ist Phase 2 der SDLC-Kette.

> **Lokale Testkonten:** Nicht anwendbar, da es noch keine ausfuehrbare Anwendung
> gibt. Es gibt keine Login-Seite und daher keinen authentifizierten UI-Screenshot;
> Design- und Architekturbeispiele stehen in den Specs.
> [Lokaler Testdaten- und Funktionsumfang](docs/local-demo.md).

Keystone soll technische Entscheidungen und Risiken als Dateien im Produkt-Repository nachvollziehbar machen: Design-Dossiers, ADRs, C4-Modelle und Bedrohungsmodelle. Menschliche Reviews geben das Design frei; Keystone soll es prüfen und ein repoübergreifendes Register erzeugen.

![Geplanter Keystone-Ablauf](docs/overview.svg)

## Geplanter Umfang

- Dossiers, ADRs, Modelle und akzeptierte Risiken auf Vollständigkeit und Aktualität prüfen.
- Freigaben aus PR-Reviews erkennen und `design.approved` sowie `risk.accepted` melden.
- Ein statisches Register und Vorlagen für Architektur-Fitness-Funktionen bereitstellen.

Geplant sind Python 3.12, Structurizr CLI und ein statisches Portal ohne Server oder Datenbank. `keystone check` ist ein **geplanter**, hier noch nicht verfügbarer Befehl. Das bestehende Plattform-ADR-Register soll in M1 abgelöst werden.

## Einstieg und Dokumentation

- [Einführung und Onboarding](INTRODUCTION.md)
- [Vision und Abgrenzung](specs/01-vision-und-abgrenzung.md)
- [Anforderungen und Akzeptanzkriterien](specs/02-anforderungen.md)
- [Dateiformate und Ereignisse](specs/03-schnittstellen-und-ereignisse.md)
- [Architektur und Umsetzungsplan](specs/04-architektur-und-plan.md)

## Engineering-Leitfaden und Agenten

- [Engineering- und Spezifikationsleitfaden](docs/engineering-guide.md)
- [Agent-Anweisungen](AGENTS.md)
- [Skills](.agents/skills/) und [Agents](.agents/agents/)
