#!/usr/bin/env python3
"""Check relative Markdown links and YAML frontmatter. No network access."""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[1]
TICK = chr(96)
INLINE = re.compile(r"""!?\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*(<[^>]*>|(?:[^()\s]|\([^()\s]*\))*)(?:\s+(?:"[^"]*"|'[^']*'|\([^)]*\)))?\s*\)""")
REFERENCE = re.compile(r"^\s{0,3}\[([^\]]+)\]:\s*(<[^>]*>|\S+)")
HTML = re.compile(r"""<(?:a|img)\b[^>]*?\b(?:href|src)\s*=\s*["']([^"']+)["']""", re.I)


def split_frontmatter(text: str):
    lines = text.splitlines()
    if not lines or lines[0].lstrip("\ufeff") != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i] in ("---", "..."):
            return "\n".join(lines[1:i]), "\n".join(lines[i + 1:])
    raise ValueError("unterminated YAML frontmatter")


def visible_lines(text: str):
    fence = None
    for n, line in enumerate(text.splitlines(), 1):
        m = re.match(r"^\s{0,3}(" + TICK + r"{3,}|~{3,})(.*)$", line)
        if m:
            marker = m.group(1)
            if fence is None:
                fence = marker
                continue
            if marker[0] == fence[0] and len(marker) >= len(fence) and not m.group(2).strip():
                fence = None
                continue
        if fence is None:
            yield n, line


def anchors(path: Path) -> set[str]:
    _, body = split_frontmatter(path.read_text(encoding="utf-8"))
    found: set[str] = set()
    counts: dict[str, int] = {}
    for _, line in visible_lines(body):
        m = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        if m:
            heading = re.sub(r"<[^>]+>", "", m.group(1))
            heading = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", heading)
            slug = re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
            count = counts.get(slug, 0)
            found.add(slug if count == 0 else f"{slug}-{count}")
            counts[slug] = count + 1
        for a in re.findall(r"""<[^>]+\b(?:id|name)\s*=\s*["']([^"']+)["']""", line):
            found.add(a)
    return found


def normalize(label: str) -> str:
    return " ".join(label.lower().split())


def main() -> int:
    errors: list[str] = []
    files = sorted(p for p in ROOT.rglob("*.md")
                   if not any(part in {".git", ".venv", "node_modules"} for part in p.relative_to(ROOT).parts))
    required = sorted((ROOT / "skills").glob("**/SKILL.md"))
    if not required:
        errors.append("skills: no SKILL.md found")
    links = 0
    frontmatters = 0

    for path in files:
        rel = path.relative_to(ROOT)
        try:
            front, body = split_frontmatter(path.read_text(encoding="utf-8"))
            if front is None and path in required:
                errors.append(f"{rel}: missing YAML frontmatter")
            if front is not None:
                data = yaml.safe_load(front)
                frontmatters += 1
                if not isinstance(data, dict):
                    errors.append(f"{rel}: YAML frontmatter must be a mapping")
                elif path in required:
                    for key in ("name", "description"):
                        if not isinstance(data.get(key), str) or not data[key].strip():
                            errors.append(f"{rel}: frontmatter requires a non-empty '{key}'")
        except (ValueError, yaml.YAMLError) as exc:
            errors.append(f"{rel}: invalid YAML frontmatter: {exc}")
            continue

        lines = list(visible_lines(body))
        definitions = {normalize(m.group(1)) for _, line in lines if (m := REFERENCE.match(line))}

        for n, line in lines:
            line = re.sub("(" + TICK + r"+).*?\1", "", line)
            targets = [m.group(1) for m in INLINE.finditer(line)]
            ref = REFERENCE.match(line)
            if ref:
                targets.append(ref.group(2))
            targets += [m.group(1) for m in HTML.finditer(line)]
            for m in re.finditer(r"\[([^\[\]]+)\]\[([^\[\]]*)\]", line):
                label = normalize(m.group(2) or m.group(1))
                if label not in definitions:
                    errors.append(f"{rel}:{n}: undefined link reference '{label}'")

            for raw in targets:
                target = raw[1:-1] if raw.startswith("<") and raw.endswith(">") else raw
                if not target:
                    continue
                parts = urlsplit(target)
                if parts.scheme or parts.netloc:
                    continue
                links += 1
                local = unquote(parts.path)
                if not local:
                    dest = path
                elif local.startswith("/"):
                    dest = ROOT / local.lstrip("/")
                else:
                    dest = path.parent / local
                dest = dest.resolve()
                if not dest.is_relative_to(ROOT):
                    errors.append(f"{rel}:{n}: link leaves the repository: {target}")
                elif not dest.exists():
                    errors.append(f"{rel}:{n}: missing target: {target}")
                elif parts.fragment and dest.is_file() and dest.suffix.lower() == ".md":
                    try:
                        if unquote(parts.fragment) not in anchors(dest):
                            errors.append(f"{rel}:{n}: missing anchor: {target}")
                    except ValueError as exc:
                        errors.append(f"{rel}:{n}: cannot read linked document: {exc}")

    for e in errors:
        print(e, file=sys.stderr)
    print(f"Checked {len(files)} Markdown files, {links} relative links, {frontmatters} YAML frontmatter blocks; {len(errors)} error(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
