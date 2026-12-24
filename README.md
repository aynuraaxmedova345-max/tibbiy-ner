# O‘zbekcha tibbiyot korpusi

## Gap darajasidagi NER korpusi

**100 000 ta gap** ikki papkada saqlanadi. [Dastlabki qism](gaplar-ner) 21 599 ta gapdan  [qo‘shimcha qism](gaplar-qoshimcha) 78 401 ta gapdan iborat. Jami 195 985 ta avtomatik NER tegi bor. Teglar tibbiy-v1.0 sxemasidan olingan. [Birlashtirilgan statistika](gaplar-qoshimcha/stats.json).


Manba [UZINFOCOM wikidata_articles_uz](https://huggingface.co/datasets/uzinfocom/wikidata_articles_uz/tree/1f8bb035335036301a45fec3872d2d67a3c900f6). Maqolalarning asl sarlavhasi va Vikipediya URL manzili har bir yozuvda saqlangan. Hugging Face kartasida litsenziya maydoni ko‘rsatilmagan. Asl sahifadagi litsenziya va mualliflik shartlarini [Vikipediya foydalanish shartlari](https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use) hamda maqola havolasi orqali tekshiring.

## Fayllar

- `corpus/*.jsonl` fayllarida har satr bitta maqola. Har bir maqola bitta submavzuga biriktirilgan.
- `corpus/metadata.csv` faylida maqola ID, sarlavha, URL, manba reviziyasi, mavzu, til, so‘z va bayt soni, matn o‘zgarganligi, SHA-256 hamda NER teglari soni bor. SHA-256 tozalangan matnga `casefold()` qo‘llangandan keyin hisoblangan.
- `corpus/stats.json` faylida tozalash auditi, submavzu va teglar bo‘yicha hisoblar bor.
- `build.py` fayli tanlash, tozalash va teglashni qayta bajaradi. Buning uchun Python va `pyarrow` kerak.

## Saralash va tozalash

Dastur sarlavha va matn boshidagi tibbiy atamalar asosida nomzodlarni saraladi. Korpus hajmi 500 000 so‘zga yaqinlashishi uchun butun maqolalar tanlandi. So‘z hisobida harfli birliklar sanaladi. Ichki apostrof yoki defis bilan birikkan birlik bitta so‘z hisoblanadi. Mustaqil raqamlar hisobga kirmaydi.

Manba matnlari dastlab qisman tozalangan. Nomzodlarda aniqlangan manba bo‘limlari, raqamli izohlar, URL va ayrim HTML teglari auditda sanalgan. Tozalashda ushbu qoldiqlar, boshqaruv belgilari, ortiqcha bo‘shliqlar, 60 so‘zdan qisqa matnlar va bir xil matnlar chiqarildi. Qisman takrorlar, imlo variantlari va qolgan manba qoldiqlari to‘liq tekshirilmagan. Maqolalar tibbiy aniqlik uchun tahrir qilinmagan.

## NER

Har bir `entities` elementi `start`, `end`, `label` va `text` maydonlariga ega. Indekslar Unicode belgilarida hisoblanadi. Boshi kiradi, oxiri kirmaydi. Python’da `text[start:end]` tegning matniga teng.

| Teg | Ma’nosi |
| --- | --- |
| DISEASE | Kasallik yoki sindrom |
| SYMPTOM | Belgi yoki simptom |
| MEDICINE | Dori yoki dori guruhi |
| PROCEDURE | Muolaja yoki amaliyot |
| TEST | Diagnostik test yoki tekshiruv |
| ANATOMY | A’zo yoki anatomik tuzilma |

Teglar lug‘at asosida avtomatik qo‘yilgan. Bir nechta moslik ayni joydan boshlansa, uzunroq atama ustun turadi. Ayrim o‘zbekcha qo‘shimchalar ham qamrab olinadi. Kontekstga bog‘liq atamalar uchun xato mosliklar bo‘lishi va lug‘atda yo‘q atamalar tegsiz qolishi mumkin. Teglar qo‘lda to‘liq tekshirilmagan, shuning uchun ularni dastlabki annotatsiya sifatida ishlating.
