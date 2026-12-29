"""Architektur als Code. Exit-Codes: 0 in Ordnung, 1 Befund, 2 Fehler."""

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from keystone import events, publish, register, scaffold
from keystone.checks import check, sarif
from keystone.model import load


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="keystone", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    checking = commands.add_parser("check", help="ADRs, Dossiers und Risiken eines Repos prüfen")
    checking.add_argument("repo", nargs="?", default=".", type=Path)
    checking.add_argument("--sarif", type=Path, help="Befunde zusätzlich als SARIF schreiben")
    checking.add_argument("--warn-days", type=int, default=30, help="Vorwarnzeit für Risiken")

    listing = commands.add_parser("register", help="Register über mehrere Repos erzeugen")
    listing.add_argument("repos", nargs="+", type=Path)
    listing.add_argument("--out", type=Path, default=Path("out/register"))

    adr = commands.add_parser("adr", help="neue Entscheidung aus Vorlage")
    adr.add_argument("title")
    adr.add_argument("--repo", default=".", type=Path)

    dossier = commands.add_parser("dossier", help="neues Design-Dossier aus Vorlage")
    dossier.add_argument("title")
    dossier.add_argument("--product", required=True)
    dossier.add_argument("--spec", required=True, help="Spec-Kennung, z. B. shop/storno")
    dossier.add_argument("--repo", default=".", type=Path)

    release = commands.add_parser("publish", help="design.approved schreiben, wenn alle zugestimmt haben")
    release.add_argument("design_ref")
    release.add_argument("--repo", default=".", type=Path)
    release.add_argument("--approvals", required=True, type=Path, help="JSON-Liste: login, group, at")
    release.add_argument("--author", required=True)
    release.add_argument("--commit", required=True)
    release.add_argument("--events", type=Path, default=Path("out/events.jsonl"))
    return parser


def _check(args) -> int:
    repo = load(args.repo)
    findings = check(repo, date.today(), args.warn_days)
    for item in findings:
        print(f"{item.level.upper():7} {item.rule:24} {item.path}: {item.message}")
    if args.sarif:
        args.sarif.parent.mkdir(parents=True, exist_ok=True)
        args.sarif.write_text(json.dumps(sarif(findings), indent=2, ensure_ascii=False), encoding="utf-8")
    errors = sum(item.level == "error" for item in findings)
    print(f"{len(repo.adrs)} ADRs, {len(repo.dossiers)} Dossiers, {len(repo.threats)} Bedrohungen: "
          f"{errors} Fehler, {len(findings) - errors} Hinweise")
    return 1 if errors else 0


def _register(args) -> int:
    data = register.collect(args.repos, date.today())
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "register.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    (args.out / "index.html").write_text(register.html(data), encoding="utf-8")
    print(f"{len(data['adrs'])} ADRs aus {len(args.repos)} Repos: {args.out / 'index.html'}")
    return 0


def _publish(args) -> int:
    approvals = json.loads(args.approvals.read_text(encoding="utf-8"))
    try:
        items = publish.build(load(args.repo), args.design_ref, approvals, args.author, args.commit)
    except publish.NotApproved as error:
        print(f"Nicht freigegeben: {error}", file=sys.stderr)
        return 1
    events.append(args.events, *items)
    print(f"{len(items)} Ereignisse in {args.events}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "check":
            return _check(args)
        if args.command == "register":
            return _register(args)
        if args.command == "publish":
            return _publish(args)
        if args.command == "adr":
            print(scaffold.new_adr(args.repo, args.title, date.today()))
        else:
            print(scaffold.new_dossier(args.repo, args.title, args.product, args.spec))
        return 0
    except (OSError, ValueError) as error:
        print(f"Fehler: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
