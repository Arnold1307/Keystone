# Einführung in Keystone

SpecLab beschreibt, was gebaut werden soll; Keystone soll festhalten, wie es gebaut wird und welche Risiken akzeptiert sind. Die maßgeblichen Designdateien liegen im jeweiligen Produkt-Repository, nicht in einer separaten Modellierungsdatenbank.

![Geplanter Keystone-Ablauf](docs/overview.svg)

## Erste Schritte

1. Lies die [Vision](specs/01-vision-und-abgrenzung.md) und die Grenzen zu SpecLab, ACTOR und Aegis.
2. Prüfe in den [Anforderungen](specs/02-anforderungen.md), wann ein Dossier und Bedrohungsmodell nötig sind und wer freigeben muss.
3. Der [Format- und Ereignisentwurf](specs/03-schnittstellen-und-ereignisse.md) zeigt Beispieldateien und Übergaben; der [Umsetzungsplan](specs/04-architektur-und-plan.md) beschreibt Meilensteine.

Das Repository enthält derzeit nur Spezifikationen. `keystone check`, Register und Vorlagen sind geplant und hier noch nicht ausführbar.

## Lokale Testdaten

Es gibt keine ausführbaren Befehle, Testkonten oder Login-Oberfläche.
Architektur- und Designbeispiele in den Specs sind Entwürfe, keine Runtime-
Fixtures; siehe [docs/local-demo.md](docs/local-demo.md).

## Engineering-Leitfaden und Agenten

- [Engineering- und Spezifikationsleitfaden](docs/engineering-guide.md)
- [Agent-Anweisungen](AGENTS.md)
- [Skills](.agents/skills/) und [Agents](.agents/agents/)
