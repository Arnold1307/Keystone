# Keystone – Architektur, Design und Bedrohungsmodell

> **Ein akzeptiertes Risiko läuft ab. Danach wird die CI rot, bis ein Mensch neu entscheidet.**

Architekturentscheidungen und Risiken veralten unbemerkt in Wikis. Keystone hält sie als Markdown und YAML neben dem Code, prüft sie bei jedem Pull Request und zählt nur Freigaben von Menschen.

Status: **erste Version (0.1.0)**, Kommandozeile und GitHub Action, noch ohne Einsatz in einem fremden Team · Phase 2 der SDLC-Kette · MIT

## In zwei Minuten ausprobieren

Braucht Python 3.12 oder neuer. Kein Server, kein Konto.

```bash
git clone https://github.com/Arnold1307/Keystone.git && cd Keystone
pip install -e ".[test]"
python demo/run_demo.py     # erfundene Daten, Ergebnis in out/demo
```

Im eigenen Repo:

```bash
keystone check .
```

## Befehle

| Befehl | Zweck |
|---|---|
| `keystone check [repo]` | ADRs, Dossiers und Risiken prüfen, wahlweise als SARIF |
| `keystone adr <Titel>` | neue Entscheidung aus Vorlage |
| `keystone dossier <Titel> --product … --spec …` | neues Design-Dossier |
| `keystone publish <DES-…> --approvals …` | `design.approved` schreiben, wenn Architektur und bei Bedrohungsmodell Security zugestimmt haben |
| `keystone register <repos…>` | Übersicht aller Entscheidungen und Risiken als HTML und JSON |

Exit-Codes: `0` in Ordnung, `1` Befund, `2` Fehler im Aufruf oder in einer Datei.

Keystone schreibt Ereignisse nach `sdlc-event/v1` in eine Datei (`--events`). Prüfen und zustellen übernimmt `sdlc-events` aus [sdlc-contracts](https://github.com/Arnold1307/sdlc-contracts).

## In GitHub Actions

```yaml
permissions: { contents: read }
steps:
  - uses: actions/checkout@v7
  - uses: Arnold1307/Keystone@main     # für den Betrieb auf einen Commit festlegen
    with:
      args: check
```

## Grenzen

- Freigaben kommen als JSON-Liste (Login, Gruppe, Zeit). Keystone fragt GitHub nicht selbst ab.
- Kein Structurizr-Export und keine Vorlagen für Fitness-Funktionen, anders als in den Specs vorgesehen.

## Mehr

- [Einführung](INTRODUCTION.md) und [Demo im Detail](docs/local-demo.md)
- [Engineering-Leitfaden](docs/engineering-guide.md) und [Agent-Anweisungen](AGENTS.md)
- [Zielbild als Grafik](docs/overview.svg). Es zeigt mehr, als heute umgesetzt ist.
- Specs: [01](specs/01-vision-und-abgrenzung.md), [02](specs/02-anforderungen.md), [03](specs/03-schnittstellen-und-ereignisse.md), [04](specs/04-architektur-und-plan.md). Sie beschreiben das Ziel; bei Abweichungen gilt der Code und der Abschnitt „Grenzen“.
- Alle Werkzeuge zusammen: `python chain-demo/run.py` in [sdlc-plattform](https://github.com/Arnold1307/sdlc-plattform)
