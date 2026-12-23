# Keystone 03: Dateiformate, Vertrag und Ereignisse

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

Status: Entwurf · 12.12.2026

## Dateien im Produkt-Repo

```
docs/
  adr/ADR-<NNN>-<titel>.md        # MADR
  design/DES-<produkt>-<nr>.md             # Design-Dossier, eins je Spec
  design/threats.yaml                      # Bedrohungsmodell des Produkts
  architecture/workspace.dsl               # C4 (Structurizr DSL)
.github/CODEOWNERS                         # docs/design/ @architektur ; threats.yaml @security
```

### Front-Matter Design-Dossier (Beispiel)

```yaml
---
design_ref: DES-shop-7@1
spec_ref: { ref: shop/storno, version: 3, checksum: "sha256:…" }
status: freigegeben            # entwurf | in_review | freigegeben | ersetzt
adrs: [ADR-012]
interfaces: ["POST /api/orders/{id}/cancel", "payment-provider:refund"]
containers: [shop-backend, payment-adapter]
data_classes: [vertraulich]
threat_model_required: true
---
```

### `threats.yaml` (Beispiel)

```yaml
- id: T-shop-21
  design_ref: DES-shop-7@1
  flow: "shop-backend -> payment-adapter (Refund)"
  stride: Tampering
  assumption: "Refund-Betrag kommt vom Client"
  mitigation: "Betrag serverseitig aus Bestellung, Signatur des Callbacks prüfen"
  status: mitigiert
- id: T-shop-22
  design_ref: DES-shop-7@1
  flow: "Storno-Log"
  stride: Repudiation
  linddun: Non-repudiation
  assumption: "Storno ohne Begründung"
  mitigation: "Pflichtgrund, Audit-Log"
  status: akzeptiert
  accepted_by: security@beispiel
  review_on: 2027-06-30
```

JSON-Schemas für Front-Matter und `threats.yaml` liegen in `schemas/` dieses Repos; der Vertrag selbst in `sdlc-contracts`.

## Vertrag `sdlc-design/v1` (neu in sdlc-contracts)

Maschinenlesbare Fassung eines freigegebenen Dossiers, wie sie im Ereignis `design.approved` und im Nachweis steht: `design_ref`, `spec_ref`, `adrs[] {id, title, status}`, `interfaces[]`, `containers[]`, `data_classes[]`, `threat_model {required, present, entries_total, accepted[] {id, stride, accepted_by, review_on}}`, `approvals[] {login, group, at}`, `source {repo, commit, path}`.

## Ereignisse

| Typ | Richtung | Wann | Payload |
|---|---|---|---|
| `spec.approved` | konsumiert (Feed) | Spec mit `design_relevant` freigegeben | Keystone legt einen Dossier-Entwurf als PR im Produkt-Repo an (Vorlage, optional Agentenvorschlag) |
| `design.approved` | produziert | Merge eines Freigabe-PR (A-7) | `sdlc-design/v1` |
| `risk.accepted` | produziert | neu akzeptiertes Risiko | `design_ref`, Threat-ID, STRIDE, `accepted_by`, `review_on` |

Zustellung nach der Zustellregel (`sdlc-kette.md` 6.1): `design.approved` ist eine **Beobachtung**, keine Übergabe mit Annahmepflicht. Die Aufgaben liegen bereits in ACTOR, das Ereignis gibt sie nur frei. ACTOR holt es über den Feed ab; company-mcp speichert es für den Nachweis.

## Schnittstellen zu Nachbarn

| Nachbar | Was | Wie |
|---|---|---|
| SpecLab | Flag `design_relevant`, Feld `design_ref` an der Spec-Version | SpecLab-Erweiterung; `design_ref` optional im Export |
| ACTOR | Aufgaben einer `design_relevant`-Spec bleiben bis `design.approved` in `READY` gesperrt; Agenten bekommen Dossier und ADRs als Kontext. **Angleichung nötig:** `AdrExportService` (Architect-Agent) schreibt heute nach `docs/adrs/` ohne Produkt-ID; künftig `docs/adr/ADR-<NNN>-<titel>.md` im MADR-Format, Status `vorgeschlagen`, als PR (nie direkt auf `main`) | Feed + Repo-Lesezugriff |
| Prüfstand | `register.json` (ADRs, Status, Nachfolger, Container ↔ Pfade, offene Risiken) | Datei aus dem Register-Lauf, URL konfigurierbar |
| company-mcp | Nachweis übernimmt `sdlc-design/v1` je Spec; Lücken `THREAT_MODEL_MISSING`, `DESIGN_NOT_APPROVED` | Ereignisse |
| company-brain | Indiziert `docs/adr`, `docs/design` | lesend über Git |
| Aegis | Liest `threats.yaml` (z. B. DAST Pflicht bei offenen Spoofing-/Tampering-Einträgen) | Datei |
| Portcullis | App-Rolle `design.publish` für die Keystone-Action | Client Credentials / CI-Föderation |
