# Tibbiy korpus NER annotatsiyasi

- **Manba:** biriktirilgan `tibbiy-korpus-100k.zip` (SHA-256 `41ff4ac2e1fa3fde02abedad6b14c45373579752f7a88b81620895fe920bd1d3`), repodagi `tibbiy-korpus-100k/` papkasida o‘zgarishsiz saqlangan (eski `corpus/` va uning teglari ishlatilmagan): 184 maqola, 10 submavzu, `stats.json` bo‘yicha 100 017 so‘z. (Topshiriqda 146 maqola / 99 995 so‘z deyilgan — mos emas, `quality_report.md` ga qarang.)
- **Tegset:** `tibbiy-v1.0` — DISEASE, SYMPTOM, MEDICINE, ANATOMY, PROCEDURE, TEST (`tagset.json`).
- **Holat:** 184/184 yozuv teglandi, 10 994 obyekt; barcha avtomatik tekshiruvlar o‘tdi. **AI annotatsiyasi — mustaqil ekspert tomonidan tasdiqlanmagan, oltin standart emas.** Avvalgi `tibbiy-ner` reposidagi korpus va avtomatik teglar ishlatilmagan.

## Fayllar

| Fayl | Mazmuni |
|---|---|
| `<submavzu>.jsonl` (10 ta) | Asl yozuvlar (barcha maydonlar, ID, metadata, manba havolalari o‘zgarmagan) + `entities` ro‘yxati |
| `tagset.json` | Amaldagi tegset, ta’riflar, changelog |
| `tagset_proposals.md` | Yangi toifa takliflari (PATHOGEN, BIO_SUBSTANCE) — tasdiqlanmagan, qo‘llanmagan |
| `guidelines.md` | Annotatsiya qo‘llanmasi: chegaralar, qo‘shimchalar, qisqartmalar, bahsli holatlar |
| `review_list.jsonl` | Kontekstga bog‘liq bahsli holatlar (150) |
| `quality_report.md`, `quality_report.json` | Sifat hisoboti va avtomatik tekshiruv natijalari |
| `progress_report.md` | Partiyalar bo‘yicha jarayon (teglangan / qolgan yozuvlar) |
| `pilot/` | Pilot teglash (20 parcha) natijalari va hisoboti |
| `work/` | Partiyalar rejasi, har partiya natijasi va tekshiruv ro‘yxati |
| `tools/` | Lug‘at (`med_lexicon.txt`), annotator (`med_annotate.py`), partiyalar (`pipeline.py`), tekshiruv (`validate.py`), hisobot (`report_md.py`) |

## Obyekt formati

```json
{"start": 120, "end": 141, "label": "DISEASE", "text": "2-tip qandli diabetga"}
```

`start` — 0 dan boshlanadigan Unicode belgi indeksi (kiradi), `end` — kirmaydi; `text == yozuv["text"][start:end]`.

## Qayta ishlash

```bash
python annotations/tools/pipeline.py init
for i in $(seq 1 10); do python annotations/tools/pipeline.py batch $i; done
python annotations/tools/pipeline.py assemble
python annotations/tools/validate.py && python annotations/tools/report_md.py
```
