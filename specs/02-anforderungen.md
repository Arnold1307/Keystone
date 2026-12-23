# Keystone 02: Anforderungen und Akzeptanzkriterien

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

Status: Entwurf · 12.12.2026

## Anforderungen

- **A-1 Auslöser.** Eine Spec braucht ein Design-Dossier, wenn SpecLab sie als `design_relevant` markiert. SpecLab schlägt die Markierung vor, wenn ein Kriterium kritisch ist, die Datenklasse `vertraulich` oder höher berührt wird oder ein Vertrag/Endpunkt genannt ist. Die Markierung setzt ein Mensch.
- **A-2 Design-Dossier.** Datei `docs/design/DES-<produkt>-<nr>.md` im Produkt-Repo mit Front-Matter (`design_ref`, `spec_ref`, `status`, `adrs`, `interfaces`, `data_classes`, `threat_model_required`) und den Abschnitten Kontext, Lösungsskizze, betroffene Schnittstellen, Alternativen, Risiken. Ein Dossier gilt für genau eine Spec-Version; eine neue Spec-Version mit geänderten Kriterien verlangt eine Dossier-Revision (`@<version>`).
- **A-3 ADRs.** Format MADR (Kontext, Entscheidung, Status, Folgen, Alternativen) unter `docs/adr/ADR-<NNN>-<titel>.md`. Status `vorgeschlagen`, `angenommen`, `abgelöst durch ADR-…`, `verworfen`. Eine abgelöste ADR nennt ihren Nachfolger.
- **A-4 Bedrohungsmodell.** `docs/design/threats.yaml` je Produkt: Einträge mit `id`, `design_ref`, Datenfluss, STRIDE-Kategorie (bei personenbezogenen Daten zusätzlich LINDDUN-Kategorie), Annahme, Gegenmaßnahme, Status (`mitigiert`, `akzeptiert`, `offen`), bei `akzeptiert`: `accepted_by`, `review_on` (max. 12 Monate). Pflicht, wenn `threat_model_required: true` (A-1).
- **A-5 C4-Modell.** `docs/architecture/workspace.dsl` (Structurizr DSL) mit mindestens Kontext- und Container-Sicht. Dossiers verweisen auf betroffene Container. Diagramme werden erzeugt, nicht gepflegt.
- **A-6 Prüfung `keystone check`.** Läuft lokal und in der Foundry-Pipeline. Prüft: Front-Matter-Schema, Existenz verlinkter ADRs, Status nicht `abgelöst` ohne Nachfolger, Pflicht-Bedrohungsmodell vorhanden, `review_on` nicht überschritten, DSL valide (Structurizr CLI `validate`). Ausgabe als Text und SARIF.
- **A-7 Freigabe G1a.** Ein Dossier ist freigegeben, wenn der PR, der `status: freigegeben` setzt, gemergt ist und von den Pflicht-Reviewern genehmigt wurde: CODEOWNERS-Gruppe `architektur` immer, Gruppe `security` wenn `threat_model_required`. Der Autor zählt nicht als Reviewer. Keystone liest die Genehmigungen über die Git-Host-API.
- **A-8 Ereignisse.** Nach dem Merge sendet die Keystone-Action `design.approved` (mit Freigebenden aus A-7) und je neu akzeptiertem Risiko `risk.accepted` an company-mcp. Bei fehlender Konfiguration schlägt der Schritt fehl (kein stilles Überspringen, Lehre aus 8a der Übersicht).
- **A-9 Register.** `keystone register` sammelt aus allen Repos im Katalog (`sdlc-plattform/catalog.yaml`) ADRs, Dossiers und Risiken und erzeugt ein statisches Portal: Liste, Suche, Status, „abgelaufene Risiken“, „ADRs ohne Verweis“, C4-Diagramme. Ersetzt `sdlc-plattform/scripts/adr-register.py`.
- **A-10 Prüfstand-Regeln.** Keystone veröffentlicht das Register zusätzlich als JSON (`register.json`). Der Prüfstand meldet einen Hinweis, wenn eine geprüfte Änderung zu einer Spec gehört, deren Dossier auf eine abgelöste ADR verweist, oder wenn Dateien eines Containers geändert werden, für den ein offenes Risiko existiert.
- **A-11 Fitness-Funktionen.** Vorlagen je Stack: Java (ArchUnit, Spring Modulith `verify()`), Python (import-linter), TypeScript (dependency-cruiser). Ein ADR kann eine Fitness-Funktion nennen (`enforced_by:`); `keystone check` prüft, dass die genannte Testdatei existiert.
- **A-13 Anschluss an den vorhandenen Vertrag.** `factory-spec/v1` hat seit 2.1.0 den optionalen Abschnitt `## Design` (`design.adrs` mit Muster `^ADR-[0-9]+$`, `design.interfaces`, `design.risks {threat, impact, mitigation, owner}`), den SpecLab bereits rendert. Er bleibt die **Kurzfassung an der Spec**; das Dossier ist die Langfassung. `keystone check` prüft die Übereinstimmung: jede ADR in `design.adrs` existiert im Repo und ist nicht `verworfen`; jede Schnittstelle in `design.interfaces` steht im Dossier; jedes Risiko in `design.risks` hat einen Eintrag in `threats.yaml`. Keystone führt **keinen zweiten Design-Abschnitt** in der Spec ein. Neu ist nur das optionale Feld `design_ref` (sdlc-contracts 2.2.0, additiv).
- **A-14 Bedrohungsmodell-Flags befüllen.** company-mcp prüft `THREAT_MODEL_MISSING` heute anhand von `threat_model_required` und `threat_model_present` im Payload von `spec.approved` (`EvidenceGaps.hasMissingThreatModel`). Diese Felder setzt bisher kein Absender, die Lücke kann also nie anschlagen. Übergang: SpecLab setzt beide Felder beim Senden von `spec.approved` (`required` = kritisches Kriterium oder `design_relevant`; `present` = `design.risks` nicht leer). Ziel: `design.approved` trägt `threat_model {required, present}` aus Keystone, und company-mcp wertet `design.approved` vorrangig aus, wenn es vorhanden ist.
- **A-12 Erinnerung.** Wöchentlicher Lauf meldet Risiken, deren `review_on` in 30 Tagen abläuft, als Aufgabe an ACTOR (Übergabe mit Receipt) und als Hinweis im Register.

## Akzeptanzkriterien

### AK-1
- **Gegeben** eine `design_relevant`-Spec mit kritischem Kriterium und ein Dossier ohne Bedrohungsmodell
- **Wenn** `keystone check` läuft
- **Dann** schlägt die Prüfung fehl und nennt `THREAT_MODEL_MISSING` mit Datei und `design_ref`
- **Kritisch** ja

### AK-2
- **Gegeben** ein Dossier-PR mit Pflicht-Bedrohungsmodell, genehmigt nur von der Gruppe `architektur`
- **Wenn** er gemergt wird
- **Dann** sendet Keystone kein `design.approved`, sondern meldet die fehlende Security-Genehmigung
- **Kritisch** ja

### AK-3
- **Gegeben** ein freigegebenes Dossier mit zwei ADRs und einem akzeptierten Risiko
- **Wenn** der Merge-Lauf endet
- **Dann** liegen in company-mcp genau ein `design.approved` mit beiden ADR-IDs und ein `risk.accepted` mit `accepted_by` und `review_on`

### AK-4
- **Gegeben** ein Dossier verweist auf ADR-003 mit Status `abgelöst durch ADR-009`
- **Wenn** der Prüfstand eine Änderung dieser Spec prüft
- **Dann** erscheint ein Hinweis mit beiden ADR-IDs

### AK-5
- **Gegeben** ein akzeptiertes Risiko mit `review_on` gestern
- **Wenn** `keystone check` läuft
- **Dann** schlägt die Prüfung fehl, und das Register zeigt das Risiko unter „abgelaufen“

### AK-6
- **Gegeben** Specs ohne `design_ref` (nicht `design_relevant`)
- **Wenn** ACTOR, Prüfstand und ai-learning sie verarbeiten
- **Dann** verhalten sich alle wie heute (additive Änderung)

### AK-7
- **Gegeben** fünf Repos im Katalog, zwei ohne `docs/adr/`
- **Wenn** `keystone register` läuft
- **Dann** enthält das Portal die ADRs der drei Repos plus die Portfolio-ADRs, und die zwei Repos stehen unter „ohne ADR-Ordner“
