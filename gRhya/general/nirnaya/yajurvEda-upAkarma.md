+++
title = "यजुर्वेद-उपाकर्म"
default_to_none = true
id = "yajurvEda-upAkarma"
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
sa = [ "यजुर्वेद-उपाकर्म",]

[timing.nirnaya_options]
maudhya_graha = "zukra"
on_flaw = "chain"
[[timing.nirnaya_options.fallbacks]]
month_number = 6

[[timing.nirnaya_options.fallbacks]]
month_number = 4
+++

## Timing
Primary day: Paurṇamāsī tithi of Śrāvaṇaḥ (lunar) month (Madhyāhnaḥ/paraviddha). The day is decided by the `upaakarma` nirNaya, which may move it (see below). Options: maudhya check: `zukra`; on flaw: `chain`; fallbacks: Bhādrapadaḥ Paurṇamāsī tithi (Madhyāhnaḥ) → Āṣāḍhaḥ Paurṇamāsī tithi (Madhyāhnaḥ).

## Description (en)
For general/non-bOdhAyana (kRSNa) Yajurveda zAkhA-s (eg. Apastamba, taittirIya). The chain zrAvaNa-pUrNimA -> bhAdrapada-pUrNimA -> ASADha-pUrNimA (each at madhyAhna, paraviddha) is checked in order, and the first one with no eclipse (before relative ghaTikA 45), saGkramaNa, or zukra mAudhya/bAlya/vArdhakya flaw is used. If all three are flawed: a mAudhya-only flaw on zrAvaNa-pUrNimA is remediable, so it is used anyway, performed zAntipUrvakam (`yajurvEda-upAkarma~zAntipUrvakam`); but an eclipse/saGkramaNa flaw on zrAvaNa-pUrNimA has no such remedy, so bhAdrapada-pUrNimA (the first switch in the chain) is used instead, accepted despite its own flaws. See also `zukla-yajurvEda-upAkarma` (zukla Yajurveda; switches to zukla-paJcamI instead) and `bOdhAyana-yajurvEda-upAkarma` (bOdhAyana zAkhA; chain is zrAvaNa -> ASADha -> bhAdrapada instead). Date is decided by the `upaakarma` nirNaya procedure in jyotisha (`jyotisha/panchaanga/temporal/festival/nirnaya/upaakarma.py`), with the primary day in `[timing]` and the fall-backs in `[timing.nirnaya_options]`.

## Description (sa)
### आपस्तम्बसूत्रेषु
(आर्तव)श्रवणा(पूर्व)पक्ष ओषधीषु जातासु हस्तेन पौर्णमास्यां वा ऽध्यायोपाकर्म।  
अग्नेर् उपसमाधानाद्य्-आज्यभागान्ते ऽन्वारब्धेषु +++(शिष्येषु)+++ काण्ड-ऋषिभ्यो जुहोति,  
सदसस्पतये, सावित्र्या, ऋग्वेदाय यजुर्वेदाय सामवेदायाथर्वणवेदायेति हुत्वा उपहोमो,  
वेदाहुतीनाम् उपरिष्टात् ण्सदसस्पतिम् इत्येके ३
परिषेचनान्तं कृत्वा  

त्रीन् अनुवाकान् आदितो ऽधीयीरन् ४  
प्रथमोत्तमाव् अनुवाकौ वा ५  
त्र्यहम् एकाहं वा क्षम्याधीयीरन् ६  
यथोपाकरणमध्यायः +++(नाम त्रीनध्यायान् अधीयीरन्, प्रथमोत्तमौ वा)+++७


### प्रक्रिया 
- [अत्र](https://vishvasa.github.io/vedAH_yajuH/taittirIyam/sUtram/ApastambaH/gRhyam/karmANi/adhyayana-vrataani/upAkaraNam/) ।
