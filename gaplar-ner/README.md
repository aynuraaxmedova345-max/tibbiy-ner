# Gap darajasidagi o‘zbekcha tibbiy NER korpusi

Ushbu bosqichda 2 197 ta manba maqolasidan 21 599 ta gap ajratildi. 100 000 ta gap maqsadidan 78 401 ta gap yetishmaydi. Qolgan hajmni to‘ldirish uchun qo‘shimcha, qayta tarqatish huquqi aniq bo‘lgan tibbiy manbalar kerak.

## Manba va tozalash

[UZINFOCOM wikidata_articles_uz](https://huggingface.co/datasets/uzinfocom/wikidata_articles_uz/tree/1f8bb035335036301a45fec3872d2d67a3c900f6) ma’lumotlari ishlatildi. Matnlar o‘zbekcha Vikipediya maqolalaridan olingan. Asl sarlavha, URL va manba reviziyasi har bir yozuvda saqlangan. Maqola mualliflari va litsenziya tafsilotlari uchun tegishli maqola tarixi va [Vikipediya foydalanish shartlari](https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use)ga qarang.

Matn NFC shakliga keltirildi. Havola va adabiyot bo‘limlari, URL va ayrim HTML belgilari chiqarildi. Gaplar tinish belgilariga ko‘ra ajratildi, qisqartmalar uchun alohida qoida ishlatildi. Oltitadan kam yoki 65 tadan ko‘p so‘zli bo‘laklar, ma’lum qolipli pandemiya maqolalari va ayrim veterinariya mavzulari chiqarildi. Takrorlar apostrof, registr va tinish belgilarini hisobga olmasdan aniqlanib, bitta nusxada saqlandi. Qisman takrorlar, barcha kontekstlar va matnning tibbiy aniqligi qo‘lda to‘liq tekshirilmagan. Boshqa korpus nusxalari bilan maqola darajasida kesishuv bo‘lishi mumkin.

## Annotatsiya

Repozitoriydagi `annotations/tools/med_annotate.py` lug‘at va kontekst qoidalariga ega annotatori gaplarga qo‘llandi. Teglar `tibbiy-v1.0` sxemasidagi DISEASE, SYMPTOM, MEDICINE, ANATOMY, PROCEDURE va TEST toifalariga tegishli. Avtomatik annotatsiya mustaqil ekspert tekshiruvidan o‘tmagan. Noaniq joylar `review_list.jsonl` faylida. Bo‘sh `entities` ro‘yxati ushbu usul gapda obyekt aniqlamaganini bildiradi.

Har bir submavzu alohida JSONL faylda. `metadata.csv` gap ID, manba maqolasi, mavzu, gap indeksi, so‘z soni, teg soni va SHA-256 qiymatini beradi. NER indekslari noldan boshlanadigan Unicode indekslaridir. Har bir teg uchun `text[start:end]` aynan obyekt matniga tengligi va teglar ustma-ust tushmasligi tekshirildi. Statistika `stats.json` faylida.

Qayta yaratish uchun repo ildizidan, PyArrow o‘rnatilgan muhitda `python gaplar-ner/build_sentences.py SOURCE.parquet tibbiy-korpus-100k` va `python gaplar-ner/annotate_and_validate.py` buyruqlarini bajaring. Manba maqolasini o‘qitish va baholash to‘plamlari orasida bo‘lmang.
