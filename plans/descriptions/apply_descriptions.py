#!/usr/bin/env python3
"""Write approved English descriptions into adyatithi festival Markdown files.

adyatithi's `content` branch keeps one `<id>.md` per festival: TOML front matter
between `+++` lines, then `## ` sections in the order Timing, Description (<lang>),
Shlokas, References, Comments. This script only ever touches the
`## Description (en)` section of a file:

  * if the section exists, its text is replaced;
  * if not, it is inserted after `## Timing` (before the first other section,
    or at the end of the file).

Everything else in the file is kept byte for byte, and each patched file is
checked again before anything is written: same front matter, same other
sections, and the description reads back exactly as intended (the same way
jyotisha's md_io.parse_festival_markdown reads it).

Inputs (any mix; later ones win for the same path):
  --reviews FILE|DIR  decisions from the review page's `reviews` collection.
                      A JSONL file (one {"id", "data": {...}} per line, as the
                      artifact database tools save it), a JSON list, or a
                      directory of one JSON document per decision.
                        accept -> final_en, else accepted_text (else a problem)
                        edit   -> final_en (else a problem)
                        reject / needs-source / comment-only -> skipped
  --mapping FILE      JSON object {path-or-id: text}.
  --rows FILE         the page's rows.json. Used to pick rows by round
                      (--round) and to warn when a draft changed after it was
                      accepted. Not a source of text by itself.

Paths may still end in `.toml` (the review page predates the move to Markdown);
they are mapped to `.md`. A path that no longer exists is looked up by its id
(the file stem); if exactly one file has that stem it is used and reported as
moved, otherwise it is refused.

Dry run by default: prints a unified diff per file and a summary. `--write`
writes the files, refuses a git tree with uncommitted changes unless
--allow-dirty, and then runs the repo's own .github/scripts/check_structure.py.

Needs Python >= 3.11 (tomllib). No other dependencies.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

FRONTMATTER_RE = re.compile(r"\A\+\+\+[ \t]*\n(.*?)\n\+\+\+[ \t]*(?:\n|\Z)", re.S)
H2_LINE_RE = re.compile(r"^##[ \t]+(.+?)[ \t]*$")
HEADING_RE = re.compile(r"^(#{1,6})(?=[ \t])")
FENCE_RE = re.compile(r"^(```|~~~)")
DESC_EN = "Description (en)"
SKIP_STATUSES = {"reject", "needs-source", ""}


class PatchError(Exception):
  pass


# --------------------------------------------------------------------------
# Markdown structure

@dataclass
class Section:
  title: str   # normalised heading text, e.g. "Description (en)"
  start: int   # offset of the "## " line in the body
  end: int     # offset where the next section starts (or len(body))


def split_frontmatter(raw: str) -> tuple[str, str, dict]:
  if "\r" in raw:
    raise PatchError("file has CR line endings; refusing to touch it")
  m = FRONTMATTER_RE.match(raw)
  if not m:
    raise PatchError("missing +++ TOML front matter")
  try:
    fm = tomllib.loads(m.group(1))
  except Exception as exc:  # noqa: BLE001
    raise PatchError(f"front matter does not parse: {exc}") from exc
  return raw[: m.end()], raw[m.end():], fm


def h2_sections(body: str) -> list[Section]:
  """H2 sections of a body, ignoring '## ' lines inside fenced code blocks."""
  starts: list[tuple[int, str]] = []
  pos = 0
  in_fence = False
  for line in body.splitlines(keepends=True):
    stripped = line.rstrip("\n")
    if FENCE_RE.match(stripped):
      in_fence = not in_fence
    elif not in_fence:
      m = H2_LINE_RE.match(stripped)
      if m:
        starts.append((pos, " ".join(m.group(1).split())))
    pos += len(line)
  return [Section(t, s, starts[i + 1][0] if i + 1 < len(starts) else len(body))
          for i, (s, t) in enumerate(starts)]


def shift_headings(text: str, delta: int) -> str:
  out = []
  in_fence = False
  for line in text.split("\n"):
    if FENCE_RE.match(line):
      in_fence = not in_fence
    elif not in_fence:
      m = HEADING_RE.match(line)
      if m:
        level = max(1, min(6, len(m.group(1)) + delta))
        line = "#" * level + line[len(m.group(1)):]
    out.append(line)
  return "\n".join(out)


def section_body(body: str, sec: Section) -> str:
  first_nl = body.find("\n", sec.start, sec.end)
  return "" if first_nl == -1 else body[first_nl + 1: sec.end]


def read_description(body: str, lang: str = "en") -> str | None:
  """The description as jyotisha reads it: section text, stripped, headings up one level."""
  for sec in h2_sections(body):
    if re.fullmatch(rf"Description\s*\({re.escape(lang)}\)", sec.title, re.I):
      return shift_headings(section_body(body, sec).strip(), -1).strip()
  return None


# --------------------------------------------------------------------------
# Patching one file

def normalise_text(text: str) -> str:
  text = text.replace("\r\n", "\n").replace("\r", "\n")
  text = "\n".join(line.rstrip() if not line.endswith("  ") else line for line in text.split("\n"))
  return text.strip()


def check_text(text: str) -> None:
  if not text:
    raise PatchError("empty description text")
  in_fence = False
  for line in text.split("\n"):
    if FENCE_RE.match(line):
      in_fence = not in_fence
    elif not in_fence and re.match(r"^#{1}[ \t]", line):
      raise PatchError("description contains a level-1 heading ('# '), which would become a "
                       "top-level '## ' section; use '## ' or deeper inside descriptions")


def patch(raw: str, text: str) -> tuple[str, str]:
  """Return (new_raw, action); action is replaced, inserted or unchanged."""
  text = normalise_text(text)
  check_text(text)
  fm_block, body, fm = split_frontmatter(raw)
  if isinstance(fm.get("description"), dict) and fm["description"].get("en"):
    raise PatchError("front matter also has description.en; resolve that by hand first")

  folded = shift_headings(text, +1)
  secs = h2_sections(body)
  existing = [s for s in secs if s.title == DESC_EN]
  if len(existing) > 1:
    raise PatchError("more than one '## Description (en)' section")

  if existing:
    sec = existing[0]
    if read_description(body) == text:
      return raw, "unchanged"
    is_last = sec.end == len(body)
    tail = "\n" if is_last else "\n\n"
    new_body = body[: sec.start] + f"## {DESC_EN}\n{folded}{tail}" + body[sec.end:]
    action = "replaced"
  else:
    after = [s for s in secs if s.title != "Timing"]
    timing = [s for s in secs if s.title == "Timing"]
    if after and timing and after[0].start < timing[0].start:
      raise PatchError("sections are out of order (Timing is not first); fix by hand")
    block = f"## {DESC_EN}\n{folded}\n"
    if after:
      pos = after[0].start
      new_body = body[:pos] + block + "\n" + body[pos:]
    else:
      # Append at the end, separated from what is there by one blank line.
      stem = body.rstrip("\n")
      new_body = (stem + "\n\n" if stem.strip() else "\n") + block
    action = "inserted"

  new_raw = fm_block + new_body
  verify(raw, new_raw, text)
  return new_raw, action


def verify(old_raw: str, new_raw: str, text: str) -> None:
  old_fm, old_body, _ = split_frontmatter(old_raw)
  new_fm, new_body, _ = split_frontmatter(new_raw)
  if old_fm != new_fm:
    raise PatchError("verify: front matter changed")
  def others(body: str) -> list[tuple[str, str]]:
    return [(s.title, body[s.start:s.end].rstrip("\n")) for s in h2_sections(body) if s.title != DESC_EN]
  if others(old_body) != others(new_body):
    raise PatchError("verify: a section other than Description (en) changed")
  titles = [s.title for s in h2_sections(new_body)]
  if titles.count(DESC_EN) != 1:
    raise PatchError("verify: expected exactly one Description (en) section")
  if "Timing" in titles and titles.index("Timing") > titles.index(DESC_EN):
    raise PatchError("verify: Description (en) ended up before Timing")
  got = read_description(new_body)
  if got != text:
    raise PatchError("verify: description does not read back as intended")
  def preamble(body: str) -> str:
    secs = h2_sections(body)
    return (body[: secs[0].start] if secs else body).strip()
  if preamble(old_body) != preamble(new_body):
    raise PatchError("verify: the text before the first section changed")


# --------------------------------------------------------------------------
# Inputs

@dataclass
class Item:
  path: str          # as given (may end in .toml)
  text: str
  source: str        # "review:<key>", "mapping"
  note: str = ""


@dataclass
class Run:
  items: dict[str, Item] = field(default_factory=dict)
  problems: list[str] = field(default_factory=list)
  warnings: list[str] = field(default_factory=list)
  skipped: dict[str, int] = field(default_factory=dict)


def load_reviews(src: Path) -> list[tuple[str, dict]]:
  docs: list[tuple[str, dict]] = []
  def add(obj: dict, fallback_id: str = "") -> None:
    data = obj.get("data", obj) if isinstance(obj, dict) else None
    if isinstance(data, dict) and "path" in data:
      docs.append((str(obj.get("id") or fallback_id), data))
  if src.is_dir():
    for p in sorted(src.rglob("*.json")):
      add(json.loads(p.read_text(encoding="utf-8")), p.stem)
    return docs
  raw = src.read_text(encoding="utf-8").strip()
  if raw.startswith("["):
    for obj in json.loads(raw):
      add(obj)
  else:
    for line in raw.splitlines():
      line = line.strip()
      if line:
        add(json.loads(line))
  return docs


def collect(args, run: Run, rows_by_path: dict[str, dict]) -> None:
  if args.reviews:
    for key, d in load_reviews(Path(args.reviews)):
      status = (d.get("status") or "").strip()
      path = d["path"]
      if status in SKIP_STATUSES:
        run.skipped[status or "comment-only"] = run.skipped.get(status or "comment-only", 0) + 1
        continue
      final = (d.get("final_en") or "").strip()
      accepted = (d.get("accepted_text") or "").strip()
      if status == "edit":
        if not final:
          run.problems.append(f"{path}: marked edit but has no final_en")
          continue
        text, note = final, "edited"
      elif status == "accept":
        text = final or accepted
        if not text:
          run.problems.append(f"{path}: accepted but no accepted_text/final_en stored; "
                              "re-accept it on the page")
          continue
        note = "accepted"
        row = rows_by_path.get(path)
        if row and not final and normalise_text(row.get("draft") or "") != normalise_text(accepted):
          run.warnings.append(f"{path}: the draft changed after it was accepted; "
                              "using the text that was accepted")
      else:
        run.problems.append(f"{path}: unknown status {status!r}")
        continue
      run.items[path] = Item(path, text, f"review:{key}", note)
  if args.mapping:
    for path, text in json.loads(Path(args.mapping).read_text(encoding="utf-8")).items():
      run.items[path] = Item(path, text, "mapping", "mapping")


def resolve(repo: Path, given: str, stems: dict[str, list[str]]) -> tuple[str | None, str]:
  rel = given[:-5] + ".md" if given.endswith(".toml") else given
  if not rel.endswith(".md"):
    # A bare id.
    hits = stems.get(given, [])
    if len(hits) == 1:
      return hits[0], "by id"
    return None, f"id {given!r} matches {len(hits)} files"
  if (repo / rel).is_file():
    return rel, ""
  stem = Path(rel).stem
  hits = stems.get(stem, [])
  if len(hits) == 1:
    return hits[0], f"moved from {rel}"
  return None, f"{rel} not found, and its id matches {len(hits)} files"


def index_stems(repo: Path) -> dict[str, list[str]]:
  stems: dict[str, list[str]] = {}
  for p in repo.rglob("*.md"):
    if p.name == "_index.md" or any(part.startswith(".") for part in p.relative_to(repo).parts):
      continue
    stems.setdefault(p.stem, []).append(str(p.relative_to(repo)))
  return stems


def git_dirty(repo: Path) -> bool:
  out = subprocess.run(["git", "-C", str(repo), "status", "--porcelain"],
                       capture_output=True, text=True, check=True).stdout
  return bool(out.strip())


# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
  ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
  ap.add_argument("--repo-root", required=True, help="adyatithi checkout (content branch)")
  ap.add_argument("--reviews", help="decisions: JSONL, JSON list or directory")
  ap.add_argument("--mapping", help="JSON {path-or-id: text}")
  ap.add_argument("--rows", help="the review page's rows.json")
  ap.add_argument("--round", type=int, action="append",
                  help="only rows of this review round (needs --rows); repeatable")
  ap.add_argument("--only", help="only paths matching this regex")
  ap.add_argument("--write", action="store_true", help="write files (default: dry run)")
  ap.add_argument("--allow-dirty", action="store_true")
  ap.add_argument("--report", help="write a JSON report here")
  ap.add_argument("--quiet-diff", action="store_true")
  args = ap.parse_args(argv)

  repo = Path(args.repo_root).resolve()
  if not args.reviews and not args.mapping:
    ap.error("give --reviews and/or --mapping")
  if args.round and not args.rows:
    ap.error("--round needs --rows")

  rows = json.loads(Path(args.rows).read_text(encoding="utf-8")) if args.rows else []
  rows_by_path = {r["path"]: r for r in rows}

  run = Run()
  collect(args, run, rows_by_path)

  items = list(run.items.values())
  if args.round:
    wanted = {str(n) for n in args.round}
    items = [i for i in items if i.source == "mapping"
             or str(rows_by_path.get(i.path, {}).get("rd")) in wanted]
  if args.only:
    rx = re.compile(args.only)
    items = [i for i in items if rx.search(i.path)]

  if args.write and not args.allow_dirty and git_dirty(repo):
    print("refusing --write: the git tree has uncommitted changes (use --allow-dirty)", file=sys.stderr)
    return 2

  stems = index_stems(repo)
  results = []
  counts: dict[str, int] = {}
  for item in sorted(items, key=lambda i: i.path):
    rel, how = resolve(repo, item.path, stems)
    res = {"given": item.path, "path": rel, "source": item.source, "note": item.note}
    if rel is None:
      res.update(action="error", error=how)
    else:
      if how:
        res["resolved"] = how
      p = repo / rel
      old = p.read_text(encoding="utf-8")
      try:
        new, action = patch(old, item.text)
        res["action"] = action
        if action != "unchanged":
          if not args.quiet_diff:
            sys.stdout.writelines(difflib.unified_diff(
              old.splitlines(keepends=True), new.splitlines(keepends=True),
              fromfile=f"a/{rel}", tofile=f"b/{rel}"))
          if args.write:
            p.write_text(new, encoding="utf-8")
      except PatchError as exc:
        res.update(action="error", error=str(exc))
    counts[res["action"]] = counts.get(res["action"], 0) + 1
    results.append(res)

  check = None
  if args.write and counts.get("replaced", 0) + counts.get("inserted", 0):
    script = repo / ".github/scripts/check_structure.py"
    if script.is_file():
      cp = subprocess.run([sys.executable, str(script), str(repo)], capture_output=True, text=True)
      check = {"returncode": cp.returncode, "output": (cp.stdout + cp.stderr).strip()[-4000:]}

  print("\n== summary ==", file=sys.stderr)
  print(f"mode: {'WRITE' if args.write else 'dry run'}; files: {len(results)}; " +
        ", ".join(f"{k} {v}" for k, v in sorted(counts.items())), file=sys.stderr)
  if run.skipped:
    print("skipped decisions: " + ", ".join(f"{k} {v}" for k, v in sorted(run.skipped.items())),
          file=sys.stderr)
  for r in results:
    if r.get("resolved"):
      print(f"  note: {r['given']} -> {r['path']} ({r['resolved']})", file=sys.stderr)
    if r["action"] == "error":
      print(f"  ERROR {r['given']}: {r['error']}", file=sys.stderr)
  for w in run.warnings:
    print(f"  warning: {w}", file=sys.stderr)
  for pr in run.problems:
    print(f"  problem: {pr}", file=sys.stderr)
  if check:
    print(f"check_structure.py: {'passed' if check['returncode'] == 0 else 'FAILED'}", file=sys.stderr)
    if check["returncode"]:
      print(check["output"], file=sys.stderr)

  if args.report:
    Path(args.report).write_text(json.dumps({
      "write": args.write, "counts": counts, "results": results, "skipped": run.skipped,
      "warnings": run.warnings, "problems": run.problems, "check_structure": check,
    }, ensure_ascii=False, indent=2), encoding="utf-8")

  failed = counts.get("error", 0) or run.problems or (check and check["returncode"])
  return 1 if failed else 0


if __name__ == "__main__":
  sys.exit(main())
