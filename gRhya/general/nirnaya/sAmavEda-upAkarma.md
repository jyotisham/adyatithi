+++
title = "सामवेद-उपाकर्म"
default_to_none = true
id = "sAmavEda-upAkarma"
tags = [ "CommonFestivals",]
jsonClass = "HinduCalendarEvent"

[timing]
default_to_none = true
month_type = "lunar_month"
month_number = 6
anga_type = "nakshatra"
anga_number = 13
kaala = "मध्याह्नः"
priority = "paraviddha"
nirnaya = "upaakarma"
jsonClass = "HinduCalendarEventTiming"

[names]
sa = [ "सामवेद-उपाकर्म",]

[timing.nirnaya_options]
maudhya_graha = "maGgala"
on_flaw = "keep"
+++

## Timing
Primary day: Hastaḥ nakshatra of Bhādrapadaḥ (lunar) month (Madhyāhnaḥ/paraviddha). The day is decided by the `upaakarma` nirNaya, which may move it (see below). Options: maudhya check: `maGgala`; on flaw: `keep`.

## Description (en)
The first hasta-nakSatra of bhAdrapada-mAsa (at madhyAhna, paraviddha). The switch rule for when this day has an eclipse/saGkrAnti/maGgala-mAudhya flaw is not yet settled, so the day is kept even then (`on_flaw = "keep"`). Date is decided by the `upaakarma` nirNaya procedure in jyotisha (`jyotisha/panchaanga/temporal/festival/nirnaya/upaakarma.py`), with the primary day in `[timing]` and the fall-backs in `[timing.nirnaya_options]`.

## Shlokas
मासि प्रौष्ठपदे ब्रह्म ब्राह्मणानां विवक्षताम्।  
अयमध्यायसमयः सामगानामुपस्थितः॥४-२८-५४॥  
---श्रीमद्वाल्मीकीये रामायणे (गीताप्रेस-संस्करणम्)  
+++(Rāmāyaṇa: the adhyāya (upākarma) season of the Sāmagas falls in Prauṣṭhapada)+++  

## References

### Primary
- Śrīmad Vālmīki-Rāmāyaṇa (Gita Press) 4.28.54
