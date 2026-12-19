# Keystone: Engineering- und Spezifikationsleitfaden

## Zweck und aktueller Stand

Keystone beschreibt Architektur-, Design- und Bedrohungsmodellierung für die SDLC-Plattform. Der aktuelle Stand besteht aus Spezifikationsdokumenten; es gibt hier keine ausführbare Anwendung. Architektur- und Sicherheitsvorschläge sind nicht als implementierte Kontrollen zu verstehen.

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
5. Links prüfen und `git diff --check` ausführen; es gibt hier keine ausführbare Architektur zum Testen.

## Abgrenzung

Der [lokale Umfang](local-demo.md) dokumentiert das Fehlen einer Runtime. Keystone beschreibt Architektur- und Designentscheidungen; operative Security-Checks und Geheimnisverwaltung liegen bei den dafür vorgesehenen Komponenten.

