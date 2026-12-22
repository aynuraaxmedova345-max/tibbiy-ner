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
