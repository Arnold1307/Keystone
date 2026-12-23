---
name: keystone-spec-change
description: Use when changing Keystone architecture, design, threat assumptions, requirements, or integration boundaries.
---

# Keystone spec change

Read [the engineering guide](../../../docs/engineering-guide.md), all four [`specs/`](../../../specs/) documents, and relevant adjacent project specs.

## Checklist

1. Define the architectural decision and the problem it addresses; verify it belongs to Keystone's design scope.
2. Trace the decision to requirements and all affected interfaces/events.
3. Describe affected trust boundaries, data flows, failure modes, and security assumptions; distinguish validated facts from assumptions.
4. Keep options and unresolved decisions visible. Do not describe a proposed control as deployed behavior.
5. Compare each claim with `src/` and the README section "Grenzen": the specs describe more than the code does. Run `pytest`, `python demo/run_demo.py` and `git diff --check`, and check Markdown links.

