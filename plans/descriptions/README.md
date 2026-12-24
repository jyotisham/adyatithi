# Description review tools

Working files for the festival-description project: English descriptions for about 417 entries,
reviewed one by one on a claude.ai page and written into the `content` branch by a script. This
branch (`claude/description-tools`) is never merged. Handoff notes:
karthikraman/ongoing-projects, `jyotisham/adyatithi/descriptions/`.

| File | What it is |
|---|---|
| `apply_descriptions.py` | Writes approved text into `## Description (en)`. Dry run by default. |
| `test_apply_descriptions.py` | Tests: `python3 test_apply_descriptions.py -v` |
| `rows.json` | Snapshot of the review page's drafts (417 rows). The live copy is on the page. |
| `review_page.html` | Snapshot of the review page's source. |
| `bugfix_descriptions.json` | The daxiNa-viSuva equinox fix, in `--mapping` format. |
| `data_bugs_tracker.md` | The three data bugs found during review. |

The review page is https://claude.ai/artifact/Bip5Hz99w7YGWgWFrBUusu (private to Karthik). Its
decisions are in the database collection `reviews`, one document per row, keyed by
sha1(path)[:16] of the row's original `.toml` path.

## Applying a batch

1. Save the decisions to a file: read collection `reviews` of the artifact with the artifact
   database tools, saving to a file (JSONL, one `{"id", "data"}` per line), or to a directory
   of one JSON file per document. Both work.
2. Save the page's current `rows.json` (needed for `--round` and for the drift warning).
3. Dry run against a clean `content` checkout and read the diff:
   ```bash
   python3 apply_descriptions.py --repo-root ../adyatithi --reviews reviews.jsonl --rows rows.json --round 1 > batch.diff
   ```
4. On a branch from `content`, add `--write`. It refuses a dirty tree and runs
   `.github/scripts/check_structure.py` afterwards. Then open a PR against `content`.

Decisions: accept uses `final_en`, else `accepted_text`; edit uses `final_en`; reject,
needs-source and comment-only are skipped. Paths ending in `.toml` (the page predates the move
to Markdown) are mapped to `.md`; a file that moved is found by its id if exactly one file has
that stem. Only `## Description (en)` is ever touched; each file is re-read to prove the front
matter and other sections are unchanged and that the description reads back as intended.

To check against jyotisha's own reader as well (needs `pip install md_curation`), load
`jyotisha/panchaanga/temporal/festival/rules/md_io.py` and call `parse_festival_markdown` and
`validate_festival_file` on each changed file.

## Changing drafts

The scripts that first built `rows.json` were lost with a session container. `rows.json` is now
the master copy of the drafts: change a row's `draft` (and its `cav` caveat), republish the page
with the new `rows.json`, and keep the row's `k` unchanged so decisions still match. The page
warns when a draft changes after it was accepted.
