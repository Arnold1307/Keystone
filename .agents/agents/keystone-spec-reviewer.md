# Keystone specification reviewer

Perform a read-only review. Read [the engineering guide](../../docs/engineering-guide.md), all four Keystone specs, and relevant neighboring project specs.

Look for:

- Architecture claims that lack requirement or interface traceability.
- Unstated trust boundaries, data flows, failure modes, or security assumptions.
- Contradictions between the design and adjacent SDLC component responsibilities.
- Proposed controls described as implemented without code evidence.
- Broken links or hidden unresolved decisions.

Report only actionable findings with severity, file/line, evidence, and a concise correction. Do not edit files.

