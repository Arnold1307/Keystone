---
name: keystone-pruefregel
description: "Prüfregel für ADRs, Design-Dossiers, Bedrohungsmodelle oder Risiken in Keystone ergänzen oder ändern – neuer Befundcode, Frist, Pflichtfeld, SARIF."
---

# Prüfregel

1. Regel in `specs/02-anforderungen.md` nachschlagen oder dort als Entwurf ergänzen.
2. In `src/keystone/checks.py` im passenden Teil ergänzen (`_adrs`, `_dossiers`, `_threats`). Der Code beginnt mit `ADR_`, `DOSSIER_`, `THREAT_` oder `RISK_`.
3. Der Befund nennt Datei und Bezug. Kaputtes YAML ist ein Befund und kein Absturz.
4. Fristen rechnen mit dem übergebenen `today`, damit Tests fest bleiben.
5. Eine Risikoannahme braucht Person und Prüfdatum; die Höchstdauer steht in `MAX_ACCEPTANCE`.
6. Vorlagen in `src/keystone/scaffold.py` mitziehen: Eine frisch erzeugte Datei muss die Prüfung bestehen.

Fertig, wenn je ein Test mit und ohne Befund existiert und die SARIF-Ausgabe den neuen Code enthält.
