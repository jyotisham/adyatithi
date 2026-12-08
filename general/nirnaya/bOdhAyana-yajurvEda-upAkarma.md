+++
title = "बोधायन-यजुर्वेद-उपाकर्म"
default_to_none = true
id = "bOdhAyana-yajurvEda-upAkarma"
tags = [ "CommonFestivals",]
jsonClass = "HinduCalendarEvent"

[timing]
default_to_none = true
month_type = "lunar_month"
month_number = 5
anga_type = "tithi"
anga_number = 15
kaala = "मध्याह्नः"
priority = "paraviddha"
nirnaya = "upaakarma"
jsonClass = "HinduCalendarEventTiming"

[names]
sa = [ "बोधायन-यजुर्वेद-उपाकर्म",]

[timing.nirnaya_options]
maudhya_graha = "zukra"
on_flaw = "chain"
[[timing.nirnaya_options.fallbacks]]
month_number = 4

[[timing.nirnaya_options.fallbacks]]
month_number = 6
+++

## Timing
Primary day: Paurṇamāsī tithi of Śrāvaṇaḥ (lunar) month (Madhyāhnaḥ/paraviddha). The day is decided by the `upaakarma` nirNaya, which may move it (see below). Options: maudhya check: `zukra`; on flaw: `chain`; fallbacks: Āṣāḍhaḥ Paurṇamāsī tithi (Madhyāhnaḥ) → Bhādrapadaḥ Paurṇamāsī tithi (Madhyāhnaḥ).

## Description (en)
For followers of the bOdhAyana zAkhA of the kRSNa-yajurveda. The chain zrAvaNa-pUrNimA -> ASADha-pUrNimA -> bhAdrapada-pUrNimA (each at madhyAhna, paraviddha; note ASADha comes before bhAdrapada here, unlike the general yajurvEda-upAkarma rule) is checked in order, and the first one with no eclipse (before relative ghaTikA 45), saGkramaNa, or zukra mAudhya/bAlya/vArdhakya flaw is used. If all three are flawed: a mAudhya-only flaw on zrAvaNa-pUrNimA is remediable, so it is used anyway, performed zAntipUrvakam (`bOdhAyana-yajurvEda-upAkarma~zAntipUrvakam`); but an eclipse/saGkramaNa flaw on zrAvaNa-pUrNimA has no such remedy, so ASADha-pUrNimA (the first switch in this chain) is used instead, accepted despite its own flaws. Date is decided by the `upaakarma` nirNaya procedure in jyotisha (`jyotisha/panchaanga/temporal/festival/nirnaya/upaakarma.py`), with the primary day in `[timing]` and the fall-backs in `[timing.nirnaya_options]`.
