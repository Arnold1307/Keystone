# Agent instructions

Read [the engineering guide](docs/engineering-guide.md), the four specs, and relevant adjacent component specs before editing Keystone.

- Code lives in `src/keystone/`, tests in `tests/`. The specs describe a wider target; the README section "Grenzen" lists what is missing. Keep it truthful.
- Keep requirements, interfaces/events, architecture, and threat assumptions consistent.
- Make trust boundaries and unresolved security decisions explicit; do not claim controls are deployed without code evidence.
- Run `pytest`, `python demo/run_demo.py` and `git diff --check`; validate Markdown links.

See the [Keystone spec-change skill](.agents/skills/keystone-spec-change/SKILL.md) and [read-only reviewer](.agents/agents/keystone-spec-reviewer.md).

## Agents and skills for this code

Read the matching file before you start; Claude Code loads them by itself.

| File | Use for |
|---|---|
| [`keystone-pruefregel`](.claude/skills/keystone-pruefregel/SKILL.md) | Skill: Prüfregel für ADRs, Design-Dossiers, Bedrohungsmodelle oder Risiken in Keystone ergänzen oder ändern |
| [`keystone-dossier-freigabe`](.claude/skills/keystone-dossier-freigabe/SKILL.md) | Skill: Design-Dossier anlegen, prüfen und als design.approved veröffentlichen; auch für Änderungen an den Freigaberegeln in publish.py |
| [`keystone-design-reviewer`](.claude/agents/keystone-design-reviewer.md) | Agent: Prüft Designs (ADR, Dossier, Bedrohungsmodell) und Änderungen an Keystones Freigabelogik auf Lücken und umgehbare Freigaben |
