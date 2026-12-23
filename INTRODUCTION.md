# Einstieg in Keystone

Ein akzeptiertes Risiko läuft ab. Danach wird die CI rot, bis ein Mensch neu entscheidet.

1. Die Demo starten: `python demo/run_demo.py`. Sie zeigt den guten und den schlechten Fall.
2. Das Werkzeug auf ein eigenes Repo loslassen: `keystone check .`.
3. Bei Interesse in die CI nehmen, siehe [README](README.md#in-github-actions).

Was Keystone nicht kann, steht im [README unter Grenzen](README.md#grenzen).

## Aufbau

Code in `src/keystone/`, Tests in `tests/`:

- `checks.py`: Regeln für `keystone check`. Reine Dateiprüfung, offline und ohne Nebenwirkung.
- `cli.py`: Architektur als Code. Exit-Codes: 0 in Ordnung, 1 Befund, 2 Fehler.
- `events.py`: Ereignisse im Umschlag sdlc-event/v1. Werkzeuge schreiben JSON-Zeilen; gesendet wird getrennt.
- `model.py`: Liest ADRs, Design-Dossiers und Bedrohungsmodelle aus einem Repo.
- `publish.py`: Baut design.approved und risk.accepted, wenn die nötigen Menschen zugestimmt haben.
- `register.py`: Register über mehrere Repos: JSON für Werkzeuge, eine HTML-Datei für Menschen.
- `scaffold.py`: Vorlagen für neue ADRs, Dossiers und Bedrohungsmodelle.

Die [Specs](specs/) beschreiben das Zielbild und sind weiter gefasst als der Code. Regeln für Änderungen stehen im
[Engineering-Leitfaden](docs/engineering-guide.md).
