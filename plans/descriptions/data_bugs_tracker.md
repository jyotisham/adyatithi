# adyatithi data bugs found during description review

Separate from the descriptions. Rechecked on `content` @ `f854f40` (2026-12-24).

| # | Issue | File(s) | Status |
|---|-------|---------|--------|
| 1 | `payOvratam` has the wrong shlokas (`dvidala-vratam`'s verse) | `general/description_only/payOvratam.md` | open: needs a source |
| 2 | `daxiNa-viSuva-dinam` says "Vernal equinox"; it is the autumnal one | `time_focus/Rtu/tropical-ayanAdi/tropical/day/08/01/daxiNa-viSuva-dinam.md` | PR jyotisham/adyatithi#50 |
| 3 | Two files share the id `mahAlakSmI-vratam` | `devatA/lakShmI/lunar_month/description_only/mahAlakSmI-vratam.md`, `devatA/lakShmI/lunar_month/tithi/07/23/mahAlakSmI-vratam.md` | open: check whether it is a bug |

## 1. `payOvratam`: wrong shlokas

Its verse ("अनिरुद्ध सुरैर्वन्द्य द्विदलव्रतमुत्तमम्…") is identical to `dvidala-vratam`'s and names
*dvidala*-vrata.

Don't copy the verse from `aditi-payOvratam` (a Phālguna vow to Aditi). The repo's own timing
puts `payOvratam` in the cāturmāsya sequence:

| vow | timing | verse addressed to |
|---|---|---|
| `zAkavratam` | āṣāḍha śu.12 → śrāvaṇa śu.12 | vāsudeva |
| `dadhi-vratam` | śrāvaṇa śu.12 → bhādrapada śu.12 | saṅkarṣaṇa |
| **`payOvratam`** | bhādrapada śu.12 → āśvina śu.12 (`payOvrata-samApanam` 07/12) | (wrong verse) |
| `dvidala-vratam` | āśvina śu.12 → kārtika śu.12 | aniruddha |

So the right verse is probably the payo-vrata saṅkalpa addressed to **pradyumna**. That is an
inference; the verse has not been found. Look where the other three came from (their references;
the Nirṇaya-sindhu or Smṛti-kaustubha cāturmāsya sections are likely). Until then leave the field
alone. Its draft description has the same mix-up (bucket C on the review page, with a suggested
rewrite).

## 2. `daxiNa-viSuva-dinam`: mislabelled equinox

The four tropical anchors are three months apart: 02/01 `viSuva-dinam` (vernal), 05/01
dakṣiṇāyana start (summer solstice), **08/01 `daxiNa-viSuva`** (autumnal), 11/01 uttarāyaṇa start
(winter solstice). Fixed in PR jyotisham/adyatithi#50 with "Autumnal equinox — the Sun crosses the
celestial equator moving southward." Its `names` were already right.

## 3. Duplicate id `mahAlakSmI-vratam`

At `b00d846` (24 Nov 2026) 13 ids were duplicated across the repo, 12 involving `description_only`,
so jyotisha may deliberately merge a description-only file with a timed file of the same id. Check
jyotisha's loader before renaming. The 16-day vrata runs `mahAlakSmI-vrata-ArambhaH` 06/09 →
`-samApanam` 06/22; the dated file is 07/23 (āśvina kṛ.8), outside that window, so it may be a
different observance. The apply script keys on paths, so it can't write to the wrong one.

## Possible timing or duplicate problems (unconfirmed)

Each is in its row's reviewer flag on the review page:
- `kAlASTamI` and `kAlabhairavASTamI` both at 08/23
- `kajjalI~tRtIyA` (05/18) vs `kajarI~tRtIyA` (06/18)
- `tiruppANAzhvAr` at Āḍi rohiṇī (usually Kārttigai)
- `purandaradAsa-ArAdhanA` at 11/30 (usually puṣya amāvāsyā, 10/30)
- `siMhAcalaM-candana-mahOtsavaH` at 02/09 (usually akṣaya-tṛtīyā, 02/03)
- `svarNa-gaurI-vratam` at 05/03 (usually bhādrapada śu.3)
- `vidyAraNya~svAmI~ArAdhanA` filed under `kAnchI-maTha`
