---
name: keystone-dossier-freigabe
description: "Design-Dossier anlegen, prüfen und als design.approved veröffentlichen; auch für Änderungen an den Freigaberegeln in publish.py."
---

# Dossier und Freigabe

## Ein Dossier schreiben
1. `keystone dossier <Titel> --product … --spec …` legt Dossier und Bedrohungsmodell an. Entscheidungen kommen als ADR dazu (`keystone adr <Titel>`).
2. Je Vertrauensgrenze mindestens eine Bedrohung nach STRIDE mit Status erfassen. Offenes bleibt als offen stehen.
3. `keystone check` ohne Befund ist die Voraussetzung für die Freigabe.

## Freigabe
- `design.approved` entsteht nur bei Status `freigegeben` und Zustimmung von Menschen aus der Gruppe Architektur, mit Bedrohungsmodell auch Security.
- Eigene Zustimmung und Bots zählen nicht (`human_approvals` in `src/keystone/publish.py`).
- Den Status auf `freigegeben` setzt ein Mensch. Ein Agent bereitet vor und fragt nach.
- Eine inhaltliche Änderung nach der Freigabe ist eine neue Version im Verweis `DES-<produkt>-<nr>@<version>`.

Fertig, wenn `keystone publish` das Ereignis schreibt oder den fehlenden Beleg nennt.
