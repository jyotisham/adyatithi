#!/usr/bin/env python3
"""Enforce adyatithi content branch Markdown, frontmatter, title, and _index.md conventions."""

from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
FRONTMATTER_RE = re.compile(r"\A\+\+\+[ \t]*\r?\n(.*?)\r?\n\+\+\+[ \t]*(?:\r?\n|\Z)", re.S)
H2_RE = re.compile(r"(?m)^##[ \t]+(.+?)[ \t]*$")
H3_RE = re.compile(r"(?m)^###[ \t]+(.+?)[ \t]*$")

ALLOWED_ENGLISH_INDEX_TITLES = frozenset({
  "+Eclipses",
  "+computation systems",
  "+day",
  "+description only",
  "+general",
  "+general-indic-non-tropical",
  "+general-indic-tropical",
  "+gregorian",
  "+images",
  "+intersections",
  "+jagadgurus",
  "+julian",
  "+lunar month",
  "+luno-tropical",
  "+misc",
  "+misc combinations",
  "+misc data",
  "+misc-fauna",
  "+misc-flora",
  "+monthly",
  "+period names",
  "+references",
  "+relative event",
  "+sci-tech",
  "+sidereal solar month",
  "+solar month",
  "+temples",
  "+time focus",
  "+tropical",
})

ALLOWED_EVENT_SECTIONS = frozenset({"Timing", "Shlokas", "References", "Comments"})
ALLOWED_REF_SUBSECTIONS = frozenset({"Primary", "Secondary"})


def check_tree(root: Path) -> list[str]:
  issues: list[str] = []

  dirs = [root] + sorted(d for d in root.rglob("*") if d.is_dir())
  for d in dirs:
    if d != root and any(part.startswith(".") for part in d.relative_to(root).parts):
      continue
    if not (d / "_index.md").is_file():
      rel = "." if d == root else str(d.relative_to(root))
      issues.append(f"{rel}: missing _index.md")

  for p in sorted(root.rglob("*.md")):
    if any(part.startswith(".") for part in p.relative_to(root).parts):
      continue
    rel = str(p.relative_to(root))
    raw = p.read_text(encoding="utf-8")
    m = FRONTMATTER_RE.match(raw)
    if not m:
      issues.append(f"{rel}: missing +++ TOML frontmatter")
      continue
    try:
      fm = tomllib.loads(m.group(1))
    except Exception as exc:
      issues.append(f"{rel}: invalid TOML frontmatter: {exc}")
      continue
    body = raw[m.end():]

    if p.name == "_index.md":
      title = fm.get("title")
      if not isinstance(title, str) or not title.startswith("+"):
        issues.append(f"{rel}: _index.md title must start with '+', got {title!r}")
      elif (
        not re.fullmatch(r"\+\d+", title)
        and not title.startswith("+offset ")
        and title not in ALLOWED_ENGLISH_INDEX_TITLES
        and not DEVANAGARI_RE.search(title)
      ):
        issues.append(f"{rel}: _index.md title {title!r} must contain Devanagari or be a whitelisted English label")
      continue

    if fm.get("jsonClass") != "HinduCalendarEvent":
      continue

    eid = fm.get("id")
    if not isinstance(eid, str) or not eid or "/" in eid or any(ch.isspace() for ch in eid):
      issues.append(f"{rel}: invalid event id {eid!r}")

    title = fm.get("title")
    if not isinstance(title, str) or not DEVANAGARI_RE.search(title):
      issues.append(f"{rel}: event title {title!r} must contain Devanagari")

    h2_matches = list(H2_RE.finditer(body))
    preamble = body[:h2_matches[0].start()] if h2_matches else body
    if preamble.strip():
      issues.append(f"{rel}: unexpected preamble before first H2 heading: {preamble.strip()[:60]!r}")

    for idx, hm in enumerate(h2_matches):
      heading = hm.group(1).strip()
      sec_end = h2_matches[idx + 1].start() if idx + 1 < len(h2_matches) else len(body)
      sec_body = body[hm.end():sec_end]
      if heading in ALLOWED_EVENT_SECTIONS:
        if heading == "References":
          for sm in H3_RE.finditer(sec_body):
            sub_title = sm.group(1).strip()
            if sub_title not in ALLOWED_REF_SUBSECTIONS:
              issues.append(f"{rel}: unexpected References subsection {sub_title!r}")
        continue
      if re.fullmatch(r"Description \([a-z]{2,3}\)", heading):
        continue
      issues.append(f"{rel}: unexpected H2 section {heading!r}")

  return issues


def main(argv: list[str] | None = None) -> int:
  args = sys.argv[1:] if argv is None else argv
  root = Path(args[0] if args else ".").resolve()
  issues = check_tree(root)
  if issues:
    for item in issues:
      print(item, file=sys.stderr)
    print(f"Found {len(issues)} structure issue(s).", file=sys.stderr)
    return 1
  print(f"Structure check passed for {root}.")
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
