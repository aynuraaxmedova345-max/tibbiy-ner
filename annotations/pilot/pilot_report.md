# Pilot teglash hisoboti (tibbiy korpus)

**Maqsad:** to‘liq teglashdan oldin tegset `tibbiy-v1.0` ta’riflarini va chegara qoidalarini sinash.
**Tanlama:** 10 submavzuning har biridan 2 tadan tasodifiy yozuv (seed 20261222), har biridan gap chegarasida kesilgan qisqa parcha (~35–60 so‘z). Jami 20 parcha.
**Fayllar:**
- `pilot_annotations.jsonl` — yakuniy pilot teglari (`entities`), dastlabki qo‘lda qo‘yilgan teglar (`entities_initial_manual`), qoidaviy annotator natijasi (`entities_rule_annotator`) va har bir o‘zgartirish sababi (`decisions`). Ofsetlar to‘liq yozuv matniga nisbatan.
- `comparison_round1.json`, `comparison_round2.json` — qo‘lda qo‘yilgan teglar bilan qoidaviy annotatorning solishtiruvi.

> Pilot teglari ham AI tomonidan qo‘yilgan (parchalarni o‘qib, qoidalar yozilishidan oldin). Bu mustaqil ekspert tasdig‘i emas; quyidagi moslik ko‘rsatkichlari faqat qoidalarning izchilligini ko‘rsatadi.

## Parchalar

| № | ID | Submavzu / hujjat | Parcha (belgilar) | Obyektlar | Toifalar | Qarorlar |
|---|---|---|---|---|---|---|
| 0 | `uzwiki-742501` | asab_va_ruhiy_salomatlik | 372–765 | 8 | DISEASE:1, SYMPTOM:7 | 1 |
| 1 | `uzwiki-827874` | asab_va_ruhiy_salomatlik | 2116–2573 | 9 | DISEASE:9 | 1 |
| 2 | `uzwiki-551989` | dori_va_davolash | 657–948 | 5 | MEDICINE:5 | 0 |
| 3 | `uzwiki-427113` | dori_va_davolash | 574–927 | 5 | MEDICINE:5 | 0 |
| 4 | `uzwiki-731454` | hazm_va_endokrinologiya | 393–717 | 6 | DISEASE:6 | 0 |
| 5 | `uzwiki-805560` | hazm_va_endokrinologiya | 222–554 | 12 | DISEASE:11, TEST:1 | 0 |
| 6 | `uzwiki-511099` | jarrohlik_va_diagnostika | 663–1004 | 5 | TEST:5 | 0 |
| 7 | `uzwiki-948821` | jarrohlik_va_diagnostika | 4170–4503 | 8 | ANATOMY:3, DISEASE:3, SYMPTOM:1, TEST:1 | 0 |
| 8 | `uzwiki-968220` | nafas_olish | 0–316 | 8 | ANATOMY:5, DISEASE:1, PROCEDURE:2 | 0 |
| 9 | `uzwiki-627809` | nafas_olish | 859–1329 | 10 | ANATOMY:3, DISEASE:2, MEDICINE:1, PROCEDURE:3, SYMPTOM:1 | 2 |
| 10 | `uzwiki-749571` | onkologiya | 2364–2781 | 12 | ANATOMY:1, DISEASE:11 | 1 |
| 11 | `uzwiki-908856` | onkologiya | 557–935 | 7 | ANATOMY:1, DISEASE:3, SYMPTOM:2, TEST:1 | 1 |
| 12 | `uzwiki-727148` | teri_kasalliklari | 2352–2688 | 2 | DISEASE:1, TEST:1 | 0 |
| 13 | `uzwiki-612665` | teri_kasalliklari | 500–833 | 8 | ANATOMY:1, DISEASE:2, SYMPTOM:5 | 1 |
| 14 | `uzwiki-858441` | umumiy_tibbiyot | 3126–3443 | 4 | ANATOMY:4 | 0 |
| 15 | `uzwiki-967793` | umumiy_tibbiyot | 2236–2706 | 6 | ANATOMY:4, PROCEDURE:2 | 0 |
| 16 | `uzwiki-483182` | yuqumli_kasalliklar | 0–331 | 9 | ANATOMY:5, DISEASE:1, TEST:3 | 0 |
| 17 | `uzwiki-516143` | yuqumli_kasalliklar | 0–328 | 7 | ANATOMY:1, DISEASE:3, SYMPTOM:3 | 0 |
| 18 | `uzwiki-615726` | yurak_qon_tomir | 955–1382 | 1 | DISEASE:1 | 0 |
| 19 | `uzwiki-456498` | yurak_qon_tomir | 0–335 | 9 | ANATOMY:6, DISEASE:3 | 1 |

## Moslik (aniq chegara + teg mosligi)

| Bosqich | Mos | Faqat annotatorda | Faqat qo‘lda | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| 1-tur (lug‘atning birinchi varianti) | 129 | 7 | 15 | 0.949 | 0.896 | 0.921 |
| 2-tur (pilotdan keyingi tuzatishlar) | 137 | 4 | 7 | 0.972 | 0.951 | 0.961 |
| Yakuniy pilot teglari vs annotator | 141 | 0 | 0 | — | — | — |

1-turdan keyin lug‘at va qoidalarga kiritilgan tuzatishlar: `adenomatoz polipoz`, `yuvenil` aniqlovchisi, `sindrom X`, `buzilgan glyukoza bardoshligi`, `nurlanish kasalligi`, `bolalik shizofreniyasi`; k/g va q/g‘ tovush almashinuvi (`kasalliklari`); `AKT skanerlash` kabi TEST kengaytmasi; a’zo + qism (`o‘pka segmenti`) birikmasi; maqola sarlavhasining bir harfli qisqartmasi (`P.ga`, `E.`); kelishikdagi a’zo fe’l birikmasiga qo‘shilmasligi (`yuraklarni transplantatsiya qilish`); `vahima` lug‘atdan chiqarildi.

## 2-turdagi farqlar bo‘yicha qarorlar (qo‘llanmaga kiritildi)

| № | Holat | Qaror |
|---|---|---|
| 0 | `apatiko-abulik` | bosh so‘zsiz elliptik sindrom nomi: teglanmaydi, tekshiruv ro‘yxatiga |
| 1 | `xavfli bolalik shizofreniyasi` | `xavfli` kasallik shakli nomiga kiradi |
| 9 | `qon ketganda`, `qon quyiladi` | fe’l shakli: teglanmaydi (faqat ot shakllari) |
| 10 | `suyak ko‘migi zararlanishlari` | a’zo + patologiya = bitta DISEASE |
| 11 | `Leykemiyava` | manbada so‘zlar qo‘shilib ketgan: teglanmaydi, tekshiruv ro‘yxatiga |
| 13 | `Oddiy Ekzema` | `oddiy` nomga kirmaydi: faqat `Ekzema` |
| 19 | `kalla` (`kalla ichki bosimi`) | ANATOMY |

## Yangi toifa ehtiyoji

Pilotda kasallik qo‘zg‘atuvchilari (`Neisser gonokokki`) va tabiiy gormon ma’nosidagi `insulin` uchun mos toifa yo‘qligi aniqlandi. Ular `tagset_proposals.md` da PATHOGEN va BIO_SUBSTANCE sifatida taklif qilindi; tasdiqlanmagan va qo‘llanmagan.
