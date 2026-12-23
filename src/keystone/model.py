"""Liest ADRs, Design-Dossiers und Bedrohungsmodelle aus einem Repo."""

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ADR_FILE = re.compile(r"(?:ADR-)?(\d{3,4})[-_].+\.md$", re.IGNORECASE)
ADR_ID = re.compile(r"ADR-(\d{1,4})", re.IGNORECASE)
ADR_DIRS = ("docs/adr", "docs/adrs", "adr", "docs/architecture/decisions", "docs/decisions")
STATUS_LINE = re.compile(r"^[\s*>-]*Status\**\s*:\**\s*(.+)$", re.IGNORECASE)
STATUS_WORDS = {
    "accepted": ("angenommen", "accepted", "akzeptiert", "freigegeben"),
    "superseded": ("abgelöst", "ersetzt", "superseded"),
    "rejected": ("verworfen", "abgelehnt", "rejected", "deprecated"),
    "deferred": ("zurückgestellt", "deferred"),
    "proposed": ("vorgeschlagen", "proposed", "entwurf", "draft"),
}


class ReadError(ValueError):
    """Die Datei ist kein lesbares YAML."""


@dataclass(frozen=True)
class Adr:
    id: str
    title: str
    status: str | None
    status_text: str
    successor: str | None
    enforced_by: list[str]
    path: str


@dataclass(frozen=True)
class Dossier:
    path: str
    meta: dict


@dataclass
class Repo:
    root: Path
    adrs: list[Adr] = field(default_factory=list)
    dossiers: list[Dossier] = field(default_factory=list)
    threats: list[dict] = field(default_factory=list)
    threats_path: str = "docs/design/threats.yaml"
    unreadable: list[tuple[str, str]] = field(default_factory=list)

    def adr(self, adr_id: str) -> Adr | None:
        return next((adr for adr in self.adrs if adr.id == normal_id(adr_id)), None)


def normal_id(text: str) -> str | None:
    match = ADR_ID.search(str(text))
    return f"ADR-{int(match.group(1)):03d}" if match else None


def front_matter(text: str) -> tuple[dict, str]:
    if not text.startswith("---\n"):
        return {}, text
    head, separator, body = text[4:].partition("\n---")
    if not separator:
        raise ReadError("Front-Matter ist nicht geschlossen")
    try:
        meta = yaml.safe_load(head) or {}
    except yaml.YAMLError as error:
        raise ReadError(f"Front-Matter ist kein YAML: {str(error).splitlines()[0]}") from error
    if not isinstance(meta, dict):
        raise ReadError("Front-Matter ist keine Zuordnung")
    return meta, body


def _status(meta: dict, body: str) -> str:
    if meta.get("status"):
        return str(meta["status"])
    lines = body.splitlines()
    for index, line in enumerate(lines):
        match = STATUS_LINE.match(line)
        if match:
            return match.group(1).strip()
        if re.match(r"^#+\s*Status\s*$", line, re.IGNORECASE):
            return next((text.strip() for text in lines[index + 1:] if text.strip()), "")
    return ""


def classify(text: str) -> str | None:
    """Das zuerst genannte Statuswort zählt: 'Angenommen (ersetzt ADR-1)' ist angenommen."""
    lowered = text.lower()
    hits = [(lowered.find(word), status) for status, words in STATUS_WORDS.items()
            for word in words if word in lowered]
    return min(hits)[1] if hits else None


def read_adr(path: Path, root: Path) -> Adr:
    meta, body = front_matter(path.read_text(encoding="utf-8-sig"))
    heading = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
    title = re.sub(r"^ADR[- ]?\d+\s*[:–-]\s*", "", heading.group(1)).strip() if heading else path.stem
    status_text = _status(meta, body)
    status = classify(status_text)
    successor = None
    if status == "superseded":
        successor = normal_id(meta.get("superseded_by") or status_text)
    enforced = meta.get("enforced_by") or []
    return Adr(
        id=f"ADR-{int(ADR_FILE.search(path.name).group(1)):03d}",
        title=title, status=status, status_text=status_text, successor=successor,
        enforced_by=[enforced] if isinstance(enforced, str) else list(enforced),
        path=path.relative_to(root).as_posix(),
    )


def load(root: Path) -> Repo:
    repo = Repo(root)
    for folder in ADR_DIRS:
        for path in sorted((root / folder).glob("*.md")):
            if ADR_FILE.search(path.name):
                try:
                    repo.adrs.append(read_adr(path, root))
                except ReadError as error:
                    repo.unreadable.append((path.relative_to(root).as_posix(), str(error)))
    for path in sorted((root / "docs/design").glob("DES-*.md")):
        relative = path.relative_to(root).as_posix()
        try:
            repo.dossiers.append(Dossier(relative, front_matter(path.read_text(encoding="utf-8-sig"))[0]))
        except ReadError as error:
            repo.unreadable.append((relative, str(error)))
    threats = root / repo.threats_path
    if threats.is_file():
        try:
            entries = yaml.safe_load(threats.read_text(encoding="utf-8")) or []
        except yaml.YAMLError as error:
            entries = []
            repo.unreadable.append((repo.threats_path, f"kein YAML: {str(error).splitlines()[0]}"))
        if isinstance(entries, list) and all(isinstance(entry, dict) for entry in entries):
            repo.threats = entries
        else:
            repo.unreadable.append((repo.threats_path, "erwartet wird eine Liste von Einträgen"))
    return repo
