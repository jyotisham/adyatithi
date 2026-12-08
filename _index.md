+++
title = "+अद्यतिथिः Adyatithi"
+++

## Intro
A repository to host details of many festivals/observances of Indian hindus

## Categorization
### Repositories
- Festivals are divided into different repositories, which are identified by paths. Example: tamil, temples/Tamil, temples/North, gRhya/general, mahApuruSha/kAnchI-maTha.
- Motivation: Not everyone is interested in every festival: example: A vaiShNava person from karNATaka may not care for a tamil nAyanAr gurupUjA. 
- Metadata about repositories are stored in repos.toml in the root of this github repo.

### Path within repository
- Each festival gets one Markdown (`.md`) file with TOML frontmatter (`+++ ... +++`).
- Within each repository, the path of a given festival is decided by its timing information. This facilitates easy lookup.
- Paths for independently determined festivals: `[repository_root]/[month_type]/[anga_type]/[month_num]/[anga_num]/[festival_id].md`, where month_type is one of `[lunar_month, solar_sidereal_month, tropical]`, and anga_type is one of `[day, tithi, nakshatra, yoga, karana]`.
- Paths for relatively determined festivals: `[repository_root]/[anchor_festival_id]/offset__[day]/[festival_id].md`, where offset `day` may be negative.
- There is provision for giving information about festivals without specifying timing (because complicated timing is more easily specified as code). In such a case, path will be `[repository_root]/description_only/[arbitrary_path]/[festival_id].md`.
- Festivals whose day is decided by a named procedure in jyotisha (`[timing] nirnaya = "..."`, with the procedure's parameters in `[timing.nirnaya_options]`; see `jyotisha/panchaanga/temporal/festival/nirnaya/`) go to `[repository_root]/nirnaya/[festival_id].md`. Their other timing fields describe the primary day, which the procedure may move. No other part of the festival engine reads them.

One can run the migrator script (jyotisha/panchaanga/temporal/festival/rules/migrator.py) to fix the path automatically.

## Field values
### Content vs computation data
- **Principle**: Everything meant for humans and subject to human editing/annotation (not mechanical computation) is treated as **Markdown content** in the body rather than structured data in frontmatter, so humans and LLMs can edit/annotate it with standard Markdown tooling.
- **Computation data (`+++ ... +++` TOML frontmatter)**: Structured fields used by the calendar engine and Hugo indexing — `id` (unchanged across migrations), `jsonClass`, `tags`, `[timing]`, `[names]`, plus Devanāgarī `title` for site rendering.
- **Human content (Markdown body sections)**:
  - `## Timing` — human-readable summary of when the event occurs (derived mechanically from `[timing]` where possible, or prose explaining complex Python `nirnaya`/applier logic).
  - `## Description (<lang>)` — keep all language descriptions together in the same `.md` page (never split into `<id>.sa.md`), always using an explicit language tag such as `## Description (en)` even when only English is present. Any headings inside a description are folded down one level (`###`, `####`, …) to avoid colliding with top-level `##` sections.
  - `## Shlokas` — verses formatted as Markdown with two trailing spaces (`  `) for hard line breaks, supporting inline `+++(comment)+++` annotations.
  - `## References` (`### Primary` / `### Secondary` bullet lists) and optional `## Comments`.
- **Site layout**: Every directory has an `_index.md` for Hugo section rendering; the `content` branch holds this Markdown corpus and is mounted as a submodule in the Hugo host repository on `master`.

### IDs and filenames
- Please don't use "/" or space in id field value. Causes problems with deciding canonical file path; and makes command line operation ugly.
- Where possible, please try to ensure that filename matches id field. (This will be periodically enforced anyway with scripts.)

### Hugo page and section titles
- Festival `.md` frontmatter `title` must be in **Devanāgarī** (taken from `names.sa[0]`, or transliterated to Devanāgarī from `names.ta[0]` or `id` when `names.sa` is absent — never left in extended HK).
- Directory `_index.md` frontmatter `title` uses the `+` prefix:
  - Indic folder names and `relative_event` folder names use **Devanāgarī** (e.g. `+पुष्कर`, `+देवता`, `+तिथि`, `+नक्षत्र`).
  - Regional folders use **Sanskrit names in Devanāgarī** (e.g. `+आन्ध्रदेशः`, `+केरलम्`, `+महाराष्ट्रम्`, `+उत्तरभारतम्`, `+उत्कलः (ओड्रदेशः)`, `+द्रविडदेशः (तमिऴ्)`).
  - Hybrid English/Indic folder names write the **Indic part in Devanāgarī** and keep the English part in English (e.g. `+आपस्तम्ब (seasonal)`, `+माध्व-misc`, `+tropical-अयनादि`, `+तिथि-वार-combinations`, `+योग intersections`).
  - Purely English or numeric structural folders keep English/numbers (e.g. `+lunar month`, `+description only`, `+01`, `+offset  00`).

### Extra timing information
- Basic information about festival timing is covered in the "Path within repository" section.
- Festivals are associated with kaala-s (time intervals), which may be one of `प्राक्तनारुणोदयः`, `सूर्योदयः`, `सूर्यास्तमयः`, `चन्द्रोदयः`, `पूर्वाह्णः`, `अपराह्णः` etc.. The default kaala is assumed to be `सूर्योदयः`. An `anga` (such as `tithi`) intersecting with an appropriate kaala determines a "festival".
- Such an intersection may happen on two consecutive days. In that case, the priority field (with values being one of `puurvaviddha, paraviddha, vyaapti`) determines the day to be chosen for the "festival".

#### Clarity about meaning of kaala values
- `प्राक्तनारुणोदयः` refers to the dawn _preceding_ a given day.

## Language and script
- Names in `names` can be provided in a variety of languages. Please use the best/ common script for the language (usually the native script). 
  - Exception to the above: Tamil entries in `names.ta` are stored in extended HK (`HK_DRAVIDIAN`, because the latter differentiates between vargIya consonants!), while their Hugo frontmatter `title` is still rendered in Devanāgarī.
