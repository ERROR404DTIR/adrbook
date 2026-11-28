#!/usr/bin/env python3
"""A local command-line manager for Architecture Decision Records."""
from __future__ import annotations
import argparse
import re
import sys
from datetime import date
from pathlib import Path

STATUSES = ("Proposed", "Accepted", "Rejected", "Superseded", "Deprecated")

def slugify(value: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    if not value:
        raise ValueError("title must contain at least one letter or number")
    return value[:64].rstrip("-")

def list_records(directory: Path) -> list[tuple[int, Path, str, str]]:
    if not directory.exists():
        return []
    found = []
    for path in sorted(directory.glob("[0-9][0-9][0-9][0-9]-*.md")):
        text = path.read_text(encoding="utf-8")
        title = next((line[2:].strip() for line in text.splitlines() if line.startswith("# ")), path.stem)
        status_match = re.search(r"^- Status: (.+)$", text, re.MULTILINE)
        found.append((int(path.name[:4]), path, title, status_match.group(1) if status_match else "Unknown"))
    return found

def create_record(directory: Path, title: str, context: str = "", decision: str = "", consequences: str = "") -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    number = max((item[0] for item in list_records(directory)), default=0) + 1
    path = directory / f"{number:04d}-{slugify(title)}.md"
    if path.exists():
        raise FileExistsError(path)
    body = f"""# {title.strip()}

- Status: Proposed
- Date: {date.today().isoformat()}

## Context

{context.strip() or "_Describe the forces and constraints behind this decision._"}

## Decision

{decision.strip() or "_Record the chosen approach._"}

## Consequences

{consequences.strip() or "_List positive, negative and follow-up consequences._"}
"""
    path.write_text(body, encoding="utf-8")
    return path

def set_status(path: Path, status: str) -> None:
    if status not in STATUSES:
        raise ValueError(f"status must be one of: {', '.join(STATUSES)}")
    if not path.is_file() or path.suffix.lower() != ".md":
        raise FileNotFoundError(f"not an ADR Markdown file: {path}")
    text = path.read_text(encoding="utf-8")
    if re.search(r"^- Status: .+$", text, re.MULTILINE):
        text = re.sub(r"^- Status: .+$", f"- Status: {status}", text, count=1, flags=re.MULTILINE)
    else:
        text = text.replace("\n", f"\n- Status: {status}\n", 1)
    path.write_text(text, encoding="utf-8")

def search_records(directory: Path, query: str) -> list[Path]:
    needle = query.casefold().strip()
    if not needle:
        raise ValueError("search query cannot be empty")
    return [path for _, path, _, _ in list_records(directory)
            if needle in path.read_text(encoding="utf-8").casefold()]

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Keep architecture decisions in version-controlled Markdown.")
    parser.add_argument("--self-test", action="store_true", help="run built-in checks and exit")
    sub = parser.add_subparsers(dest="command")
    new = sub.add_parser("new", help="create a numbered ADR")
    new.add_argument("title")
    new.add_argument("--context", default="")
    new.add_argument("--decision", default="")
    new.add_argument("--consequences", default="")
    new.add_argument("--directory", type=Path, default=Path("docs/adr"))
    listing = sub.add_parser("list", help="list records and their statuses")
    listing.add_argument("--directory", type=Path, default=Path("docs/adr"))
    search = sub.add_parser("search", help="search ADR contents")
    search.add_argument("query")
    search.add_argument("--directory", type=Path, default=Path("docs/adr"))
    status = sub.add_parser("status", help="change the status of an ADR")
    status.add_argument("file", type=Path)
    status.add_argument("value", choices=STATUSES)
    return parser

def self_test() -> None:
    import tempfile
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp) / "adr"
        first = create_record(root, "Use SQLite", "Need local storage", "Choose SQLite", "Portable file")
        second = create_record(root, "Adopt REST")
        assert first.name.startswith("0001-") and second.name.startswith("0002-")
        assert len(search_records(root, "sqlite")) == 1
        set_status(first, "Accepted")
        assert "Status: Accepted" in first.read_text(encoding="utf-8")
        try:
            slugify(" !!! ")
        except ValueError:
            pass
        else:
            raise AssertionError("empty slug should be rejected")
    print("ADRBook self-test: OK")

def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.self_test:
            self_test()
        elif args.command == "new":
            print(create_record(args.directory, args.title, args.context, args.decision, args.consequences))
        elif args.command == "list":
            for number, path, title, status in list_records(args.directory):
                print(f"{number:04d}  [{status}]  {title}  ({path})")
        elif args.command == "search":
            for path in search_records(args.directory, args.query):
                print(path)
        elif args.command == "status":
            set_status(args.file, args.value)
            print(f"Updated {args.file}: {args.value}")
        else:
            parser.print_help()
            return 2
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
