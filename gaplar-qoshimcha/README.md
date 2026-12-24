# Qo‘shimcha tibbiy NER gaplari

Bu papkada 78 401 ta yangi lotin yozuvidagi gap bor. Repo ichidagi [avvalgi 21 599 ta gap](../gaplar-ner) bilan birga to‘plam 100 000 ta gapdan iborat. Har ikki qism yozuv IDlari va normalizatsiyadan keyingi matn takrorlari bo‘yicha birgalikda tekshirildi. Umumiy hajm va teglar taqsimoti [statistika faylida](stats.json) berilgan.

Yangi gaplar submavzular bo‘yicha JSONL fayllarga ajratilgan. Katta mavzular bir nechta ketma-ket fayldan iborat. Maqomini aniqlash qiyin bo‘lgan teglar alohida `review_list.jsonl` faylida keltirilgan. Bu fayl korpus gaplari hisobiga kirmaydi. `metadata.csv` gap ID, matn xeshi, fayl nomi, manba hujjati va teglar sonini saqlaydi.

## Annotatsiya

Annotatsiya uchun [tibbiy-v1.0](../annotations/tagset.json) va repodagi lug‘at hamda kontekst qoidalaridan foydalanildi. Toifalar DISEASE, SYMPTOM, MEDICINE, ANATOMY, PROCEDURE va TEST. Har bir tegda `start`, `end`, `label` va `text` bor. `start` indeksiga mos belgi obyektga kiradi, `end` indeksiga mos belgi obyektga kirmaydi. Indekslar noldan boshlanadi va Unicode belgilarida hisoblanadi. Bo‘sh `entities` ro‘yxatida avtomatik usul aniqlagan obyekt yo‘q. Teglar qo‘lda to‘liq tekshirilmagan va ekspert tasdiqlagan baholash to‘plami maqomiga ega emas.

## Manba va litsenziya

Gaplar O‘zbekiston Respublikasi Raqamli texnologiyalar vazirligining Digitaluz korpusidagi `Health and Medicine` domenidan, Tahrirchi to‘plamidan tanlandi. Har bir gapda korpus reviziyasi, Parquet fayli, satrlar guruhi, hujjat satri va hujjat IDsi saqlanadi. Digitaluz bazasi ODC-By 1.0 shartlarida e’lon qilingan. Tahrirchi o‘z to‘plamini MIT litsenziyasi bilan e’lon qilgan va litsenziya xabarnomasi ushbu papkaga qo‘shilgan. Asl kitoblarning qayta tarqatish huquqi nashrma-nashr tasdiqlanmagan. [Digitaluz korpusi](https://huggingface.co/datasets/Digitaluz/uzbek-language-corpus/tree/69767c13e8b22eba7ac23ce1e99bb72a6e048cf0) · [Tahrirchi UzBooks V2](https://huggingface.co/datasets/tahrirchi/uz-books-v2) · [MIT xabarnomasi](TAHRIRCHI-LICENSE.txt)

Matnlar tibbiy atamalar, gap uzunligi, yozuv turi va texnik belgilar bo‘yicha saralangan. Ayrim OCR xatolari, qisman o‘xshash gaplar va mavzu chegarasidagi yozuvlar qolgan bo‘lishi mumkin. Identifikator shakllari bo‘yicha avtomatik filtr qo‘llangan. Manba tili va tibbiy mazmun to‘liq ekspert tekshiruvidan o‘tmagan.

## Qayta annotatsiya

Repo ildizida `python gaplar-qoshimcha/annotate.py /path/to/nomzodlar.jsonl` buyrug‘ini bajaring. Ushbu skript [annotatsiya qoidalarini](../annotations/tools/med_annotate.py) ishlatadi. Baholash uchun ajratishda bir manba hujjatidagi gaplar bir bo‘limda saqlansin.
