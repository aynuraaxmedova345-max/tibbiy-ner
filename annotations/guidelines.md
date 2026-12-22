# Tibbiy NER annotatsiya qo‘llanmasi (tegset `tibbiy-v1.0`)

Bu qo‘llanma pilot teglash (10 submavzu × 2 parcha) natijasida yozildi va to‘liq korpusni teglashda ishlatildi. Misollar shu korpusdan olingan.

## 1. Umumiy tamoyillar

1. **Kontekst ustun.** So‘z lug‘atda bo‘lishi yetarli emas: teg so‘zning shu gapdagi ma’nosiga qarab qo‘yiladi (masalan, *insulin*, *qovoq*, *koronavirus*, *ko‘z*).
2. **Matn o‘zgartirilmaydi.** Imlo xatosi, qo‘shilib ketgan so‘z (`Leykemiyava`) yoki g‘alati bo‘shliq bo‘lsa ham manba matni o‘zgarmaydi. Bunday holat teglanmaydi va tekshiruv ro‘yxatiga yoziladi.
3. **Ustma-ust tushish yo‘q.** Bir belgi faqat bitta obyektga tegishli. Ichma-ich (nested) obyektlar yo‘q: eng to‘liq ma’noli birlik tanlanadi (`oshqozon saratoni` = DISEASE, ichidagi `oshqozon` alohida ANATOMY bo‘lmaydi).
4. **Ofsetlar.** `start` — noldan boshlanadigan Unicode belgi indeksi (kiradi), `end` — kirmaydi; `text == matn[start:end]`.
5. **Noaniqlik.** Kontekstdan aniq bo‘lmasa, teg qo‘yilmaydi va holat `review_list.jsonl` ga sabab bilan yoziladi. Taxminiy teg qo‘yilgan holatlar ham (masalan, bir harfli qisqartma) ro‘yxatga yoziladi.

## 2. Chegaralar va qo‘shimchalar

- **Token chegarasi.** Obyekt so‘z chegarasida boshlanadi va tugaydi. O‘zbek tilidagi grammatik qo‘shimchalar (ko‘plik `-lar`, egalik `-i/-si`, kelishik `-ning/-ni/-ga/-da/-dan/-dagi`, yuklamalar) obyekt ichida qoladi: `azitromitsinning`, `buyraklarda`, `insultning`.
- **So‘z yasovchi qo‘shimchalar** yangi so‘z hosil qiladi va lug‘at mosligini buzadi: `qonli`, `og‘riqsiz`, `kasallik` (≠ `kasal`) alohida baholanadi.
- **Tovush almashinuvi** hisobga olinadi: `kasallik → kasalligi`, `og‘riq → og‘rig‘i`, `yurak → yuragi`.
- **Chekka tinish belgilari** obyektga kirmaydi: `(KT)` da faqat `KT`.
- **Qisqartma nuqtasi** qisqartmaning bir qismi: `P.ga`, `E.`.

## 3. Ko‘p so‘zli obyektlar

| Holat | Qoida | Misol |
|---|---|---|
| A’zo + patologiya | bitta DISEASE | `o‘pka emboliyasi`, `surunkali buyrak etishmovchiligi`, `qorin bo‘shlig‘i a’zolari kasalliklari` |
| A’zo + og‘riq/shish | bitta SYMPTOM | `bosh og‘rig‘i`, `tomoq og‘rig‘i`, `qorin og‘rig‘i` |
| A’zo + tekshiruv | bitta TEST | `o‘pka angiografiyasi`, `buyrak biopsiyasi` |
| A’zo + muolaja | bitta PROCEDURE | `buyrak transplantatsiyasi`, `o‘pka transplantatsiyasi` |
| A’zo + qism | bitta ANATOMY | `buyrak arteriyalari`, `o‘pka segmenti`, `suyak to‘qimalari` |
| Nomga kiruvchi aniqlovchi | DISEASE ichida | `o‘tkir appenditsit`, `2-tip qandli diabet`, `atipik autizm`, `xavfli bolalik shizofreniyasi`, `yuvenil polipozi sindromi` |
| Daraja bildiruvchi so‘z | kirmaydi | `og‘ir`, `yengil`, `oddiy` (`Oddiy Ekzema` → faqat `Ekzema`) |
| Eponim + kasallik/sindrom | bitta DISEASE | `Rett sindromi`, `Kron kasalligi`, `Peutz-Jeghers sindromi`, `Lyme kasalligi` |
| Sifat + sindrom | bitta DISEASE | `abulik-akinetik sindrom`, `nefrotik sindrom` |
| Kasallik + “kasalligi/infeksiyasi” | bitta DISEASE | `COVID-19 infeksiyasi`, `Gipertoniya kasalligi`, `zardob kasalligi` |
| Fe’l birikmasi | a’zo birikmaga qo‘shilmaydi | `yuraklarni transplantatsiya qilish` → `yuraklarni` (ANATOMY) + `transplantatsiya` (PROCEDURE) |

A’zo nomi tushum/jo‘nalish/o‘rin/chiqish kelishigida bo‘lsa (`-ni`, `-ga`, `-da`, `-dan`), u keyingi so‘z bilan birikma hosil qilmaydi, chunki bu fe’l birikmasining bo‘lagi.

## 4. Qisqartmalar

- Standart qisqartmalar teglanadi: `COVID-19`, `SARS` (kasallik), `OITS`, `CLL`, `AML`, `EKG`, `KT`, `KTA`, `MRT`, `PZR`.
- Qavs ichidagi qisqartma oldingi obyekt bilan bir xil teg oladi: `kompyuter tomografiyasi (KT)`, `adenomatoz polipoz (FAP)`.
- `OIV` (virus) teglanmaydi, `OIV infeksiyasi` va `OITS` — DISEASE.
- Ensiklopedik **bir harfli qisqartma** (maqola sarlavhasining bosh harfi: `P.` = penitsillin, `E.` = ekzema, `F.` = farmakoterapiya, `A.` = amputatsiya) sarlavha teglangan toifa bilan teglanadi, lekin har biri tekshiruv ro‘yxatiga ham yoziladi. Ortidan bosh harfli so‘z kelsa (ism-sharif bosh harfi bo‘lishi mumkin), teglanmaydi.

## 5. Toifalar bo‘yicha qoidalar va bahsli chegaralar

### DISEASE
- Umumiy so‘zlar yolg‘iz teglanmaydi: `kasallik`, `infeksiya`, `yallig‘lanish`, `patologiya`. Aniqlangan sinf teglanadi: `yuqumli kasalliklar`, `virusli infeksiya`, `siydik yo‘llari infeksiyasi`.
- `saraton`, `o‘sma`, `o‘simta`, `karsinoma`, `metastaz` — DISEASE. Istisno: `ko‘richak o‘simtasi` / `chuvalchangsimon o‘simta` (appendiks) — ANATOMY.
- Jarohat va zaharlanish (`travma`, `suyak sinishi`, `zaharlanish`) — DISEASE. `shok` — DISEASE.
- **Qo‘zg‘atuvchi ma’nosi teglanmaydi:** `gripp virusi`, `ko‘kyo‘tal tayoqchasi`, `Helicobacter pylori`, `SARS-CoV-2`, `yangi koronavirus`. `koronavirus` faqat kasallik ma’nosida (`koronavirus infeksiyasi`, `koronavirus pandemiyasi`, `koronavirus holatlari`) DISEASE.
- Hematologik holatlar: `anemiya`, `leykopeniya`, `trombotsitopeniya` — DISEASE; `leykotsitoz` — SYMPTOM (topilma).

### SYMPTOM
- Ot yoki otlashgan shakl teglanadi: `qusish`, `ko‘ngil aynishi`, `qon ketishi`, `nafas qisilishi`, `harakatsizlik`.
- Fe’l shakllari teglanmaydi: `teri qichishadi`, `qon ketganda`, `ko‘karadi`, `nafasi qisib`.
- Klinik/laborator topilmalar: `splenomegaliya`, `taxikardiya`, `giperglikemiya`, `proteinuriya`, `toshmalar`, `pufakchalar`.
- `yuqori qon bosimi` — SYMPTOM (belgi), `gipertenziya`, `arterial gipertenziya` — DISEASE (tashxis). `gipotenziya` — SYMPTOM.
- Psixik belgilar: `apatiya`, `abuliya`, `gallyutsinatsiya`, `vasvasa` — SYMPTOM. Umumiy his-tuyg‘u so‘zlari (`vahima`, `qo‘rquv`, `tashvish`) teglanmaydi.

### MEDICINE
- Dori nomi, guruhi va sinfi: `azitromitsin`, `antibiotiklar`, `makrolidlar`, `kortikosteroidlar`, `diabetga qarshi preparatlar`.
- Vaksina, zardob, kontrast modda va davolash eritmalari: `vaksina`, `zardob`, `kontrast moddalar`, `glyukoza eritmasi`, `qon o‘rnini bosuvchi suyuqliklar`.
- Umumiy `dori`, `preparat`, `dori vositasi` yolg‘iz teglanmaydi.
- Kimyoviy xomashyo/oraliq modda teglanmaydi: `6-aminopenitsillin kislota`.
- **`insulin`**: dori sifatida yuborilsa/buyurilsa — MEDICINE (`insulin terapiyasi`, `insulin inyeksiyasi`, `insulin qabul qilish`, `kiritilgan insulin`, `insulin 100 birlik/ml`, `insulinlar`). Tabiiy gormon ma’nosida — teglanmaydi (`oshqozon osti bezi insulin ishlab chiqaradi`, `qondagi insulin miqdori`, `insulin sekretsiyasi`, `insulinga sezgirlik`). `insulin qarshiligi`/`insulin rezistentligi` — DISEASE. `insulin shoki` (psixiatriyada insulinokomatoz davo) — PROCEDURE. Aniq bo‘lmasa — tekshiruv ro‘yxati.
- `adrenalin`, `noradrenalin`, `interferon`, `immunoglobulin` — xuddi shu tamoyil (dori yoki organizm moddasi).

### ANATOMY
- A’zo, qism, to‘qima, tizim, hujayra turi: `oshqozon osti bezi`, `markaziy nerv sistemasi`, `eritrotsitlar`, `suyak ko‘migi`, `shilliq qavat`.
- Umumiy `a’zo`, `organ`, `to‘qima`, `hujayra` yolg‘iz teglanmaydi; aniqlangan guruh teglanadi: `ichki a’zolar`, `kovak a’zolari`.
- Suyuqliklar (`qon`, `siydik`, `so‘lak`) yolg‘iz teglanmaydi; `qon tomirlari` — ANATOMY.
- `ko‘zda tutilgan`, `ko‘zga tashlanadi` iboralaridagi `ko‘z` teglanmaydi. `qovoq` faqat ko‘z konteksti bo‘lsa ANATOMY (sabzavot ma’nosi teglanmaydi).

### PROCEDURE va TEST farqi
- Maqsad hal qiladi: **diagnostika** — TEST, **davolash/jarrohlik/profilaktika** — PROCEDURE.
- `biopsiya` (diagnostika maqsadida) — TEST; `gemodializ`, `dializ` — PROCEDURE; `qon quyish` — PROCEDURE; `emlash`, `vaksinatsiya` — PROCEDURE.
- `laparoskopiya` — PROCEDURE (asosan davo maqsadida), `endoskopiya`, `gastroskopiya`, `bronxoskopiya`, `punksiya`, `lumbal punksiya` — TEST.
- `operatsiya`, `jarrohlik amaliyoti`, `jarrohlik aralashuvi` — PROCEDURE; `jarrohlik` fan sohasi sifatida teglanmaydi.
- Umumiy `davolash`, `terapiya`, `tekshiruv`, `test` yolg‘iz teglanmaydi; `fizioterapiya`, `kimyoterapiya`, `ultratovush tekshiruvi`, `teri prik testi` teglanadi.
- `rentgen nurlari` dagi `rentgen` teglanmaydi.

## 6. Tekshiruv ro‘yxati (`review_list.jsonl`)

Har bir yozuvda: `id`, `topic`, `batch`, `start`, `end`, `text`, `candidate_labels`, `reason`, `decision`, `context`. `decision` qiymati `teglanmadi` (teg qo‘yilmagan) yoki `teglandi (LABEL)` (taxminiy teg qo‘yilgan) bo‘ladi. Bu ro‘yxat inson ko‘rib chiqishi uchun mo‘ljallangan.

## 7. Usul haqida

Annotatsiya AI tomonidan bajarildi: korpusni o‘qish asosida tuzilgan lug‘at (`tools/med_lexicon.txt`), o‘zbek qo‘shimchalarini tanish va yuqoridagi kontekst qoidalari (`tools/med_annotate.py`) partiyalar bo‘yicha qo‘llandi, har partiyadan keyin namunalar va tekshiruv ro‘yxati ko‘rib chiqildi. Avvalgi `tibbiy-ner` reposidagi teglar manba yoki to‘g‘ri javob sifatida ishlatilmagan. Natija mustaqil ekspert tomonidan tasdiqlanmagan va oltin standart emas.
