# Sifat hisoboti

- **Tegset versiyasi:** `tibbiy-v1.0` (toifalar: DISEASE, SYMPTOM, MEDICINE, ANATOMY, PROCEDURE, TEST)
- **Manba:** Biriktirilgan tibbiy-korpus-100k.zip (SHA-256 41ff4ac2e1fa3fde02abedad6b14c45373579752f7a88b81620895fe920bd1d3); README/stats: 184 maqola, 100 017 so'z. Topshiriqda 146 maqola / 99 995 so'z deb ko'rsatilgan - mos emas (ochiq masala).
- **Annotatsiya turi:** AI (lug'at + kontekst qoidalari) annotatsiyasi; mustaqil ekspert tomonidan tasdiqlanmagan; oltin standart emas
- **Hisobot yaratilgan:** 2026-12-22T06:17:57+00:00
- **Holat:** barcha 184 yozuv teglandi; avtomatik tekshiruvlar: hammasi o‘tdi

## Umumiy ko‘rsatkichlar

| Ko‘rsatkich | Qiymat |
|---|---|
| Manba yozuvlari | 184 |
| Annotatsiya yozuvlari | 184 |
| Obyektlar jami | 10994 |
| Tegsiz qolgan yozuvlar | 0 |
| Bahsli holatlar (tekshiruv ro‘yxati) | 150 |

## Toifa bo‘yicha teglar soni

| Toifa | Obyektlar |
|---|---|
| DISEASE | 4442 |
| SYMPTOM | 1288 |
| MEDICINE | 1216 |
| ANATOMY | 2903 |
| PROCEDURE | 580 |
| TEST | 565 |

## Mavzu (fayl) bo‘yicha

| Fayl | Yozuvlar | Obyektlar | Tegsiz | DISEASE | SYMPTOM | MEDICINE | ANATOMY | PROCEDURE | TEST |
|---|---|---|---|---|---|---|---|---|---|
| asab_va_ruhiy_salomatlik | 14 | 682 | 0 | 402 | 97 | 62 | 101 | 12 | 8 |
| dori_va_davolash | 15 | 904 | 0 | 236 | 68 | 363 | 131 | 103 | 3 |
| hazm_va_endokrinologiya | 17 | 1830 | 0 | 715 | 208 | 313 | 505 | 38 | 51 |
| jarrohlik_va_diagnostika | 14 | 1293 | 0 | 269 | 140 | 114 | 355 | 195 | 220 |
| nafas_olish | 12 | 449 | 0 | 174 | 42 | 17 | 145 | 34 | 37 |
| onkologiya | 9 | 898 | 0 | 486 | 85 | 10 | 235 | 41 | 41 |
| teri_kasalliklari | 4 | 249 | 0 | 113 | 40 | 22 | 71 | 1 | 2 |
| umumiy_tibbiyot | 4 | 394 | 0 | 135 | 19 | 10 | 192 | 31 | 7 |
| yuqumli_kasalliklar | 81 | 2548 | 0 | 1237 | 403 | 247 | 556 | 71 | 34 |
| yurak_qon_tomir | 14 | 1747 | 0 | 675 | 186 | 58 | 612 | 54 | 162 |

## Bahsli holatlar

| Sabab | Soni |
|---|---|
| bir harfli qisqartma maqola sarlavhasi deb taxmin qilindi | 122 |
| insulin: dori (MEDICINE) yoki tabiiy gormon ma'nosi kontekstdan aniq emas | 17 |
| adrenalin: dori yoki tabiiy gormon/mediator ma'nosi aniq emas | 3 |
| gap boshidagi bosh harfli so'z + kasallik/sindrom: eponim ekanligi aniq emas | 3 |
| interferon: dori yoki organizm oqsili ma'nosi aniq emas | 1 |
| bosh so'zi tushib qolgan elliptik sindrom nomi | 1 |
| manbada ikki so'z qo'shilib ketgan ('Leykemiya va'); matn o'zgartirilmaydi | 1 |
| dori emas, sintez xomashyosi bo'lgan kimyoviy modda | 1 |
| belgi fe'l shaklida ifodalangan | 1 |

| Qaror | Soni |
|---|---|
| teglandi | 122 |
| teglanmadi | 28 |

To‘liq ro‘yxat: `review_list.jsonl` (har bir yozuvda kontekst, nomzod teglar, sabab va qaror).

## Avtomatik tekshiruvlar (`tools/validate.py`)

| Tekshiruv | Natija |
|---|---|
| Manba fayllari (tibbiy-korpus-100k/) baytma-bayt o‘zgarmagan (SHA-256) | ✅ o‘tdi |
| Annotatsiya yozuvlari soni manba bilan mos (har fayl va jami) | ✅ o‘tdi |
| ID lar yagona | ✅ o‘tdi |
| ID to‘plami manba va metadata.csv bilan bir xil | ✅ o‘tdi |
| Har bir annotatsiya ID si manbada bor | ✅ o‘tdi |
| text maydoni manbadagi bilan aynan bir xil | ✅ o‘tdi |
| text ning SHA-256 qiymati manba sha256 maydoni va metadata.csv bilan mos | ✅ o‘tdi |
| Boshqa barcha maydonlar va ularning tartibi o‘zgarmagan (faqat entities qo‘shilgan) | ✅ o‘tdi |
| Har bir yozuvda entities ro‘yxati bor | ✅ o‘tdi |
| Har bir obyektda faqat start, end, label, text | ✅ o‘tdi |
| Teglar faqat amaldagi tegsetdan | ✅ o‘tdi |
| 0 ≤ start < end ≤ len(text) | ✅ o‘tdi |
| text[start:end] == obyekt matni | ✅ o‘tdi |
| Obyekt chekkasida bo‘sh joy yo‘q | ✅ o‘tdi |
| Obyektlar ustma-ust tushmaydi | ✅ o‘tdi |
| Obyektlar start bo‘yicha tartiblangan | ✅ o‘tdi |
| Ustki indeks belgilari (¹²³…) soni manba bilan bir xil | ✅ o‘tdi |
| Tekshiruv ro‘yxatidagi ofsetlar matnga mos | ✅ o‘tdi |

## Pilot va namuna tekshiruvlari

**Pilot** (`pilot/pilot_report.md`): 20 parcha, 141 obyekt. Qo‘lda qo‘yilgan pilot teglari bilan annotator mosligi: 1-tur F1 0.921 → 2-tur F1 0.961 → qarorlardan keyin yakuniy pilot teglari bilan yakuniy annotator to‘liq mos (141/141). Pilot teglari ham AI tomonidan qo‘yilgani uchun bu mustaqil baho emas.

**Tasodifiy namuna tekshiruvlari** (AI tomonidan kontekstni o‘qib baholandi; har birida topilgan xato turlari tuzatildi va barcha partiyalar qayta ishlandi — `progress_report.md`):

| Namuna | Obyektlar | To‘liq to‘g‘ri (teg + chegara) | Xatolar | Asosiy xato turlari |
|---|---|---|---|---|
| 1 (seed 2026) | 60 | 53 | 7 | `Gepatit C` harfi tushib qolgan, `gepatit A virusi` qo‘zg‘atuvchi ma’nosi, `appendiks o‘simtasi` (a’zo), `2-toifa diabet`, `podagra artriti` |
| 2 (seed 777) | 60 | 55 | 5 | a’zo zanjirlari qisqa: `aorta yoyi anevrizmasi`, `yurak toj tomirlari yetishmovchiligi`, `buyrak gipoplaziyasi` |
| 3 (seed 31337) | 50 | 43 | 7 | gistologik/tur aniqlovchilari tushib qolgan: `anaplastik`, `adenoskuamoz`, `eozinofil`, `antral` |
| 4 (seed 424242) | 50 | 45 | 5 | noto‘g‘ri birikma (`shilliq qavati infektsiyaning`), `reanimatsiya bo‘limi`, `yurak glikozidlari`, `yurak-qon tomir kasalliklari`, fe’l shaklidagi `olib tashlanadi` |

Xatolarning aksariyati chegara xatosi edi (teg to‘g‘ri, obyekt qisqa yoki uzun). 4-namunadan keyingi tuzatishlardan so‘ng yangi mustaqil namuna olinmagan, shuning uchun yakuniy aniqlik o‘lchanmagan; oxirgi namunalarga ko‘ra taxminan 85–92% oralig‘ida deb qarash kerak. To‘liq qamrov (recall) o‘lchanmagan: lug‘atda yo‘q kam uchraydigan atamalar teglanmay qolgan bo‘lishi mumkin.

## Cheklovlar va ochiq masalalar

1. **Manba statistikasi mos emas.** Topshiriqda 146 maqola va 99 995 so‘z deyilgan, biriktirilgan `tibbiy-korpus-100k.zip` (SHA-256 `41ff4ac2…bd1d3`) esa 184 maqola, `stats.json`/`README.md` bo‘yicha 100 017 so‘zdan iborat. Annotatsiya biriktirilgan fayl bo‘yicha bajarildi; boshqa versiya mo‘ljallangan bo‘lsa, qayta ishlash kerak. (`word_count` maydonlari yig‘indisi 100 017; boshqa tokenlash bilan so‘z soni biroz farq qilishi mumkin.)
2. **Tegset takliflari tasdiqlanmagan:** PATHOGEN va BIO_SUBSTANCE (`tagset_proposals.md`). Ular tasdiqlanmaguncha qo‘zg‘atuvchilar va gormon ma’nosidagi `insulin` (51 uchrash) teglanmagan.
3. **Tekshiruv ro‘yxati** (150 holat) inson ko‘rib chiqishini kutmoqda; ularning 122 tasi bir harfli sarlavha qisqartmalari (taxminiy teg qo‘yilgan), 17 tasi insulin, 3 tasi adrenalin.
4. **Umumiy so‘zlar siyosati** (`kasallik`, `infeksiya`, `terapiya`, `a’zo` teglanmaydi) va **fe’l shaklidagi belgilar** teglanmasligi — loyiha qarori; boshqa siyosat tanlansa, qayta ishlash kerak.
5. **Ekspert tasdig‘i yo‘q.** Bu AI annotatsiyasi; oltin standart sifatida foydalanishdan oldin mustaqil ekspert tekshiruvi kerak.
6. Avvalgi `tibbiy-ner` reposidagi 500 ming so‘zli korpus va avtomatik teglar manba yoki to‘g‘ri javob sifatida ishlatilmagan.

