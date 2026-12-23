# Keystone: Engineering- und Spezifikationsleitfaden

## Zweck und aktueller Stand

Keystone ist ein Kommandozeilen-Werkzeug in Python (`src/keystone/`) mit Tests und Demo. Die Specs beschreiben ein weiter gefasstes Zielbild. Was davon fehlt oder bewusst anders gelöst ist, steht im [README unter Grenzen](../README.md#grenzen).

## Regeln für den Code

- Python 3.12, so wenig Abhängigkeiten wie möglich. Fertige Werkzeuge aufrufen, nicht nachbauen.
- Neues Verhalten zuerst als Test. `pytest` und `python demo/run_demo.py` müssen grün sein.
- Fehlt ein Beleg, ist das Ergebnis „nicht belegt“, nie „in Ordnung“.
- Fremde Eingaben nie durch eine Shell geben, Geheimnisse und Personendaten nie ausgeben.
- Neue oder geänderte Ereignisse brauchen Schema und Fixture in `sdlc-contracts`.

## Verbindliche Dokumente

Lies die vier Dateien in [`specs/`](../specs/) als zusammenhängende Grundlage:

1. [Vision und Abgrenzung](../specs/01-vision-und-abgrenzung.md) legt Ziele und Grenzen fest.
2. [Anforderungen](../specs/02-anforderungen.md) formuliert erwartete Eigenschaften.
3. [Schnittstellen und Ereignisse](../specs/03-schnittstellen-und-ereignisse.md) beschreibt Abhängigkeiten und Integrationsverträge.
4. [Architektur und Plan](../specs/04-architektur-und-plan.md) dokumentiert den Zielentwurf und offene Schritte.

Die [Projektübersicht](overview.svg) dient zur Orientierung. Bei Konflikten zwischen Grafik und Text die Spezifikationen klären, nicht stillschweigend die Grafik als neue Norm behandeln.

## Änderungsablauf

1. Vor dem Entwurf alle vier Specs und die relevante Nachbar-Spezifikation der SDLC-Kette lesen.
2. Jede Architekturänderung mit Anforderungen und betroffenen Schnittstellen verknüpfen.
3. Vertrauensgrenzen, Datenflüsse, Identitäten, Geheimnisse, Ausfall- und Missbrauchsszenarien explizit halten, sofern sie vom Entwurf betroffen sind.
4. Annahmen und offene Entscheidungen sichtbar markieren. Keine Sicherheitskontrolle als umgesetzt darstellen, solange kein Codebeleg existiert.
5. Links prüfen, `pytest`, `python demo/run_demo.py` und `git diff --check` ausführen.

## Abgrenzung

Die [Demo](local-demo.md) zeigt, was lokal läuft. Keystone beschreibt Architektur- und Designentscheidungen; operative Security-Checks und Geheimnisverwaltung liegen bei den dafür vorgesehenen Komponenten.

## Git-Historie und Pull Requests

Für freigegebene Historienbereinigungen gilt die lokale
[Checkliste](../.agents/skills/git-historienbereinigung/SKILL.md): Zugangsdaten zuerst
sperren oder rotieren, Referenzen und Sicherungen prüfen und GitHub-PR-Refs gesondert behandeln.
