# Hand-off prompt: Smṛti-Kaustubha shlokas for adyatithi (Jyeṣṭha → Phālguna)

Paste everything below the line into a new Claude Code session that has the repositories
`jyotisham/adyatithi` and `stotrasamhita/smriti-kaustubha` attached (`jyotisham/jyotisha` only if a code
change is ever needed). The plan files and review-page tools live in `jyotisham/adyatithi`, branch
`claude/serene-franklin-1ao2fi` (a side branch on the old history; never merged), under `plans/` (moved there from `jyotisham/jyotisha`,
branch `claude/cloud-session-question-hxioje`).

---

## Task

Add verses (shlokas) from the **Smṛti-kaustubha** of Anantadeva (Nirṇaya Sāgara Press, 2nd ed., 1931) to
**existing** festival entries in `jyotisham/adyatithi`, one lunar month at a time, starting with **Jyeṣṭha**.
Chaitra and Vaiśākha are already done (adyatithi PRs #39, #40, #41). Work month by month in this order:

| Month | Printed pages | Folder in `stotrasamhita/smriti-kaustubha/content/samvatsara/` | Plan section |
|---|---|---|---|
| Jyeṣṭha | 117–137 | `jyestha-krtyam` | §5.3 |
| Āṣāḍha | 137–148 | `ashadha-krtyam` | §5.4 |
| Śrāvaṇa | 148–200 | `shravana-krtyam` | §5.5 |
| Bhādrapada | 201–287 | `bhadrapada-krtyam` | §5.6 |
| Āśvina | 287–357 | `ashvina-krtyam` | §5.7 |
| Kārtika | 358–427 | `kartika-krtyam` | §5.8 |
| Mārgaśīrṣa | 427–432 | `margashirsha-krtyam` | §5.9 |
| Pauṣa | 432–439 | `pausha-krtyam` | §5.10 |
| Māgha | 439–513 | `magha-krtyam` | §5.11 |
| Phālguna | 513–519 | `phalguna-krtyam` | §5.12 |
| Adhika-māsa, saṅkrānti etc. | 520–580 | `adhimasa`, `sankranti`, … | §5.13–5.14, §6.6 |

Large months (Śrāvaṇa, Bhādrapada, Āśvina, Kārtika, Māgha) may be split into two PRs.

## Inputs

1. **The plan:** `jyotisham/adyatithi`, branch `claude/serene-franklin-1ao2fi`,
   file `plans/smriti_kaustubha_festival_upgrade.md` (§5 per month lists the candidate items, entry ids,
   key verses and pages) and `plans/smriti_kaustubha_notes.md` (fuller working notes). Treat these as a guide
   to *what to look for*, not as the source of verse text.
2. **The verse text:** always take it from the cleaned, tagged text in
   `stotrasamhita/smriti-kaustubha/content/samvatsara/<month>/*.md`, **not** from the raw OCR in
   `source/ocr/`. In those files:
   - `{{< pg N >}}` = printed page break (use it for page numbers in references);
   - `{{< q src="…" >}}…{{< /q >}}` = a quotation and its source (use the source for the attribution line);
   - `{{< corr ocr="…" >}}X{{< /corr >}}` = an OCR fix already made, keep X;
   - `{{< fn >}}…{{< /fn >}}` = 1931 footnote (variant reading), drop it from the shloka;
   - `[?]` = doubtful reading. **Keep `[?]` in the drafted text**; the reviewer decides whether to remove it.
   `docs/proofreading/<month>.md` lists every correction and doubtful reading by page if you need detail.
3. **The target:** `jyotisham/adyatithi`, branch **`content`** (the default branch since 8 Dec 2026; `master`
   is now only a Hugo scaffold). Each entry is `<id>.md`: TOML front matter between `+++` lines, then `##`
   sections in the order Timing, Description (<lang>), Shlokas, References, Comments (see `_index.md` on
   `content`). Find an entry with `git grep -lF 'id = "<id>"' -- '*.md'`, or use
   `plans/sk_review_page/entries.py`. Tithi entries live under `…/lunar_month/tithi/MM/TT/`
   (month 01 = Chaitra; tithi 16–30 = kṛṣṇa pakṣa, amānta).

## Scope rules (decided by the owner — do not change)

- **Only add `shlokas` text and Smriti Kaustubham references to entries that already exist.**
- **No new festival files.** The plan's "NEW" items are out of scope for now; list them in the PR as "left out".
- **No timing changes** (`kaala`, `priority`, month/tithi numbers). Different traditions (e.g. Smṛti-muktāphala)
  decide these differently; the plan's §4 FIX list is deferred. If an added verse disagrees with an entry's
  current timing, add the verse anyway and say so in the review note and the PR body.
- Don't duplicate: before adding, check the entry's existing `shlokas`. Compare normalised text (drop spaces,
  daṇḍas, digits, avagraha; treat a class nasal before a consonant as anusvāra). Add only verses not already
  present. If an entry already has exactly SK's verse, add only the page reference.
- Skip ekādaśī entries unless the owner asks (Jyeṣṭha: the nirjalā jala-kumbha mantra was added on request), long prayoga/pūjā procedures, homa/kuṇḍa material, and udyāpana details.

## Formatting conventions (match PRs #40 and #41)

- Append to the existing `## Shlokas` section after a blank line, or create the section if absent. Every verse
  line ends in two spaces (a Markdown hard break); blank lines separate blocks. Never edit or reorder existing
  verses. `apply_decisions.py` does all of this; draft the text in items without the trailing spaces.
- Each source gets a header line ending in `---`, e.g. `वाराहे---`, `मदनरत्ने स्कान्दे---`, `अर्घ्य-मन्त्रः---`.
  Set verses as half-verse lines ending `।` and `॥`. A short gloss may go in parentheses on its own line.
- End every added block with the line `---स्मृतिकौस्तुभे`.
- References: the spelling is exactly `Smriti Kaustubham p.NNN` or `p.NNN-NNN`, as a bullet under
  `## References` → `### Primary` if the entry has primary references, else `### Secondary` (created if needed).
  If the entry already cites Smriti Kaustubham, widen that reference instead of adding a second one
  (`replace_ref` in the item).
- After editing, run `python3 .github/scripts/check_structure.py .` in the adyatithi checkout (the PR check runs
  it too). To see the files as jyotisha reads them, `md_io.parse_festival_markdown` from jyotisha
  (`jyotisha/panchaanga/temporal/festival/rules/md_io.py`, needs `pip install md_curation`).

## Workflow per month (the owner approves every edit before anything is pushed)

1. Read the plan's section for the month and the month's `content/` files.
2. List the adyatithi entries for that month (and any entries the plan names), and draft the additions under
   the rules above, as a JSON list of items in the format of `plans/sk_review_page/build_page.py` (`doc, key, id, file, existing, after, ref, refkey, note`).
   Notes should flag overlaps, `[?]` readings, and timing disagreements.
3. **Build the review page from the committed template** — don't design a new one. In `jyotisham/adyatithi`
   (same branch as the plan), `plans/sk_review_page/` has `template.html` (the exact page used for Vaiśākha),
   `build_page.py` (its docstring gives the item fields; `example_items.json` shows two real items) and
   `apply_decisions.py`. Write your items to a JSON file, then run
   `python3 plans/sk_review_page/build_page.py items.json "Jyeṣṭha" "117–137" decisions-jyestha review.html`
   and republish it to the existing review page, https://claude.ai/artifact/9PDEq4wcTCs9HFZEa5PC5F, which
   declares a database (one page serves every month; each month's decisions go to its own collection). Read
   the decisions back by listing that collection with the artifact tools of your session (the database
   list call). Give the owner the link and a short summary table in chat. Do not push anything yet.
   Keep the month's items JSON and the script that made it in `plans/sk_review_page/items/`
   (see `make_jyestha.py`: `python3 items/make_<month>.py <adyatithi content checkout> items/<month>.json`).
4. When the owner says they are done, save the decisions (the list call can save them to a file, or write one
   `<doc>.json` per decision into a folder), then run
   `python3 plans/sk_review_page/apply_decisions.py items.json <decisions file or folder> /path/to/adyatithi`
   on a fresh branch (step 5). It applies only approved items, uses the owner's edited text, prints what they
   changed, and checks each file's front matter and section order. Tell the owner what they edited.
   `python3 plans/sk_review_page/test_apply_decisions.py` tests the script.
5. In `jyotisha/adyatithi`: branch `claude/smriti-kaustubha-<month>-shlokas` from the latest `content`
   (apply here, per step 4; run the `plans/` scripts from a separate checkout of the plan branch so `plans/`
   stays out of the month's PR), commit and push. Commit message: a summary line, a short bullet list of entries,
   "Timing is unchanged. Reviewed and approved entry by entry.", and the attribution lines your session asks for.
6. Open a PR against `content` titled `Add <Month> shlokas from Smriti Kaustubham`, with a table of entry / added / pages and
   notes for `[?]` readings and timing disagreements. No PR template exists in the repo.
7. Merge only when the owner says so. Before merging, check that the `check-content` check on the PR head
   has passed (`generate (3.12)` was failing on `content` itself as of 24 Dec 2026, for a reason unrelated to
   this work) (`gh api repos/jyotisham/adyatithi/commits/<sha>/check-runs`). Use a merge commit
   (`gh api -X PUT repos/jyotisham/adyatithi/pulls/<n>/merge -f merge_method=merge -f sha=<sha>`).
   Note: `gh pr …` commands use GraphQL and may be blocked; use `gh api` REST calls.
8. Move to the next month.

## Examples to copy

- Merged PRs: jyotisham/adyatithi #40 (Chaitra) and #41 (Vaiśākha) — look at their diffs for the shape of the
  additions and references (they predate the Markdown move; on `content` the same text sits under
  `## Shlokas` and `## References`).
- Known quirks found so far: `[?]` marks in the source are kept unless the owner removes them; the nṛsiṃha arghya
  mantra has "हिरण्याक्ष [?]"; the śukla-yugādi pūrvāhṇa verse disagrees with current yugādi timing.

## Don't

- Don't push or open a PR before the owner has approved the batch on the review page.
- Don't change timing, add new festivals, or edit `stotrasamhita/smriti-kaustubha`.
- Don't take verse text from the raw OCR when the cleaned `content/` text exists.
