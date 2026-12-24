#!/usr/bin/env python3
"""Tests for apply_descriptions.py. Run: python3 test_apply_descriptions.py -v"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import apply_descriptions as ad  # noqa: E402

FM = '''+++
title = "त्रेतायुगादिः"
id = "trEtAyugAdiH"
jsonClass = "HinduCalendarEvent"

[timing]
anga_type = "tithi"
+++
'''
TIMING = "## Timing\nObserved on Śukla-Navamī.\n"
SHLOKAS = "## Shlokas\nअमा पातश्च॥  \nद्वितीयः॥  \n"
REFS = "## References\n### Primary\n- Matsya Puranam\n"


def doc(*sections, lead="\n"):
  return FM + lead + "\n".join(sections)


class PatchTests(unittest.TestCase):
  def test_replace_existing(self):
    raw = doc(TIMING, "## Description (en)\nOld text.\n", SHLOKAS)
    new, action = ad.patch(raw, "New text.")
    self.assertEqual(action, "replaced")
    self.assertEqual(new, doc(TIMING, "## Description (en)\nNew text.\n", SHLOKAS))

  def test_replace_last_section(self):
    raw = doc(TIMING, "## Description (en)\nOld.\n")
    new, _ = ad.patch(raw, "New.")
    self.assertEqual(new, doc(TIMING, "## Description (en)\nNew.\n"))

  def test_insert_between_timing_and_shlokas(self):
    raw = doc(TIMING, SHLOKAS, REFS)
    new, action = ad.patch(raw, "Text.")
    self.assertEqual(action, "inserted")
    self.assertEqual(new, doc(TIMING, "## Description (en)\nText.\n", SHLOKAS, REFS))

  def test_insert_only_timing(self):
    raw = doc(TIMING)
    new, _ = ad.patch(raw, "Text.")
    self.assertEqual(new, doc(TIMING, "## Description (en)\nText.\n"))

  def test_insert_no_sections(self):
    raw = FM
    new, _ = ad.patch(raw, "Text.")
    self.assertEqual(new, FM + "\n## Description (en)\nText.\n")

  def test_insert_before_sa_description(self):
    sa = "## Description (sa)\nसंस्कृतम्।\n"
    raw = doc(TIMING, sa, SHLOKAS)
    new, _ = ad.patch(raw, "Text.")
    self.assertEqual(new, doc(TIMING, "## Description (en)\nText.\n", sa, SHLOKAS))

  def test_unchanged_is_idempotent(self):
    raw = doc(TIMING, SHLOKAS)
    once, _ = ad.patch(raw, "Text with `code`.")
    twice, action = ad.patch(once, "Text with `code`.")
    self.assertEqual(action, "unchanged")
    self.assertEqual(once, twice)

  def test_headings_folded_and_read_back(self):
    raw = doc(TIMING, SHLOKAS)
    text = "Intro.\n\n## Verses\nMore."
    new, _ = ad.patch(raw, text)
    self.assertIn("### Verses", new)
    self.assertEqual(ad.read_description(ad.split_frontmatter(new)[1]), text)

  def test_h1_refused(self):
    with self.assertRaises(ad.PatchError):
      ad.patch(doc(TIMING), "# Title\nText.")

  def test_fenced_hash_lines_ignored(self):
    raw = doc(TIMING, SHLOKAS)
    text = "Intro.\n\n```\n## not a heading\n```"
    new, _ = ad.patch(raw, text)
    self.assertIn("```\n## not a heading\n```", new)
    self.assertEqual([s.title for s in ad.h2_sections(ad.split_frontmatter(new)[1])],
                     ["Timing", "Description (en)", "Shlokas"])

  def test_shloka_trailing_spaces_kept(self):
    raw = doc(TIMING, SHLOKAS)
    new, _ = ad.patch(raw, "Text.")
    self.assertIn("अमा पातश्च॥  \n", new)

  def test_crlf_refused(self):
    with self.assertRaises(ad.PatchError):
      ad.patch(doc(TIMING).replace("\n", "\r\n"), "Text.")

  def test_bad_frontmatter_refused(self):
    with self.assertRaises(ad.PatchError):
      ad.patch("+++\nid = \n+++\n" + TIMING, "Text.")

  def test_frontmatter_description_refused(self):
    raw = FM.replace("[timing]", '[description]\nen = "x"\n\n[timing]') + "\n" + TIMING
    with self.assertRaises(ad.PatchError):
      ad.patch(raw, "Text.")

  def test_empty_text_refused(self):
    with self.assertRaises(ad.PatchError):
      ad.patch(doc(TIMING), "  \n")


class CliTests(unittest.TestCase):
  def setUp(self):
    self.tmp = tempfile.TemporaryDirectory()
    self.repo = Path(self.tmp.name) / "repo"
    (self.repo / "a/01/02").mkdir(parents=True)
    (self.repo / "b/05/20").mkdir(parents=True)
    (self.repo / "c").mkdir()
    (self.repo / "d").mkdir()
    (self.repo / "a/01/02/fest.md").write_text(doc(TIMING, SHLOKAS), encoding="utf-8")
    (self.repo / "b/05/20/moved.md").write_text(doc(TIMING), encoding="utf-8")
    (self.repo / "c/dup.md").write_text(doc(TIMING), encoding="utf-8")
    (self.repo / "d/dup.md").write_text(doc(TIMING), encoding="utf-8")
    for args in (["init", "-q"], ["add", "-A"],
                 ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "x"]):
      subprocess.run(["git", "-C", str(self.repo), *args], check=True)
    self.out = Path(self.tmp.name)

  def tearDown(self):
    self.tmp.cleanup()

  def reviews(self, docs):
    p = self.out / "reviews.jsonl"
    p.write_text("\n".join(json.dumps({"id": f"k{i}", "data": d}) for i, d in enumerate(docs)))
    return p

  def run_main(self, *argv):
    report = self.out / "report.json"
    rc = ad.main(["--repo-root", str(self.repo), "--quiet-diff", "--report", str(report), *argv])
    return rc, json.loads(report.read_text())

  def test_decisions(self):
    rv = self.reviews([
      {"path": "a/01/02/fest.toml", "status": "accept", "accepted_text": "Accepted.", "final_en": ""},
      {"path": "b/03/27/moved.toml", "status": "edit", "final_en": "Edited."},
      {"path": "c/dup.toml", "status": "reject"},
      {"path": "c/dup.toml.x", "status": "", "comment": "hmm"},
    ])
    rc, rep = self.run_main("--reviews", str(rv))
    self.assertEqual(rc, 0)
    self.assertEqual(rep["counts"], {"inserted": 2})
    moved = [r for r in rep["results"] if r["given"].startswith("b/")][0]
    self.assertEqual(moved["path"], "b/05/20/moved.md")
    self.assertEqual(rep["skipped"], {"reject": 1, "comment-only": 1})
    # Dry run wrote nothing.
    self.assertNotIn("Description", (self.repo / "a/01/02/fest.md").read_text())

  def test_write_and_dirty_refusal(self):
    rv = self.reviews([{"path": "a/01/02/fest.toml", "status": "accept", "accepted_text": "A."}])
    rc, rep = self.run_main("--reviews", str(rv), "--write")
    self.assertEqual(rc, 0)
    self.assertIn("## Description (en)\nA.\n", (self.repo / "a/01/02/fest.md").read_text())
    rc = ad.main(["--repo-root", str(self.repo), "--quiet-diff", "--reviews", str(rv), "--write"])
    self.assertEqual(rc, 2)

  def test_problems(self):
    rv = self.reviews([
      {"path": "a/01/02/fest.toml", "status": "edit", "final_en": ""},
      {"path": "b/05/20/moved.toml", "status": "accept"},
    ])
    rc, rep = self.run_main("--reviews", str(rv))
    self.assertEqual(rc, 1)
    self.assertEqual(len(rep["problems"]), 2)

  def test_ambiguous_moved_refused(self):
    m = self.out / "m.json"
    m.write_text(json.dumps({"x/dup.toml": "T.", "dup": "T."}))
    rc, rep = self.run_main("--mapping", str(m))
    self.assertEqual(rc, 1)
    self.assertEqual(rep["counts"], {"error": 2})

  def test_round_filter_and_drift_warning(self):
    rows = self.out / "rows.json"
    rows.write_text(json.dumps([
      {"path": "a/01/02/fest.toml", "rd": "1", "draft": "Revised draft."},
      {"path": "b/05/20/moved.toml", "rd": "2", "draft": "B."},
    ]))
    rv = self.reviews([
      {"path": "a/01/02/fest.toml", "status": "accept", "accepted_text": "Old draft."},
      {"path": "b/05/20/moved.toml", "status": "accept", "accepted_text": "B."},
    ])
    rc, rep = self.run_main("--reviews", str(rv), "--rows", str(rows), "--round", "1")
    self.assertEqual(rc, 0)
    self.assertEqual([r["given"] for r in rep["results"]], ["a/01/02/fest.toml"])
    self.assertEqual(len(rep["warnings"]), 1)


if __name__ == "__main__":
  unittest.main()
