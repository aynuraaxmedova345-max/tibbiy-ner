# Tegset takliflari (tibbiy korpus)

Amaldagi tegset: `tibbiy-v1.0`. Quyidagi takliflar **tasdiqlanmagan** va **hech bir yozuvga qo‘llanmagan**. Tasdiqlansa: (1) tegset `tibbiy-v1.1` ga ko‘tariladi va `tagset.json` changelog yangilanadi, (2) yangi teg qo‘llanishidan oldin barcha 184 yozuv shu teg uchun qayta tekshiriladi (shu jumladan tekshiruv ro‘yxatidagi tegishli holatlar), (3) sifat hisoboti qayta yaratiladi.

Misollardagi ofsetlar `annotations/<mavzu>.jsonl` dagi `text` maydoniga nisbatan (Unicode belgilari, 0 dan, `end` kirmaydi).

## 1. PATHOGEN — kasallik qo‘zg‘atuvchisi

- **Ta’rif:** kasallik qo‘zg‘atuvchi mikroorganizm yoki parazit nomi (virus, bakteriya, zamburug‘, sodda jonivor), lotincha binomial nomlar, guruh nomlari (`streptokokklar`) va “X virusi / X tayoqchasi” iboralari.
- **Nega kerak:** korpusda qo‘zg‘atuvchi nomlari ko‘p (taxminan 140 dan ortiq uchrash, 70 dan ortiq yozuvda; asosan `yuqumli_kasalliklar`, `dori_va_davolash`). v1.0 da ular teglanmaydi, chunki DISEASE emas.
- **Mavjud toifalardan farqi:** DISEASE kasallikning o‘zi (`sil`, `gripp`, `COVID-19`), PATHOGEN uni keltirib chiqaruvchi organizm (`Mycobacterium tuberculosis`, `gripp virusi`, `SARS-CoV-2`). ANATOMY faqat inson tanasi tuzilmalari uchun.
- **Haqiqiy misollar:**
  - `uzwiki-731642` [647:673] `Mycobacterium tuberculosis` — “…ingibitsiya qilishga olib keladi. Mycobacterium tuberculosis, shuningdek, ko'pchilik gram-manfiy bakteriyalarg…”
  - `uzwiki-728331` [2781:2800] `Helicobacter pylori` — “…terapiyaning bir qismi sifatida Helicobacter pylori bilan bog'liq oshqozon va o'n ikki barmoqli ichak…”
  - `uzwiki-693085` [92:102] `SARS-CoV-2` — “…Ogʻir oʻtkir nafas olish sindromi koronavirusi 2 (SARS-CoV-2) maqolasiga qarang.”
  - `uzwiki-443410` [232:244] `gripp virusi` — “…gemolitik streptokokklar, stafilokokklar, gripp virusi, Fridlender tayoqchasi…”
  - `uzwiki-858441` [3169:3188] `Neisser gonokokkini` — “…kasal onadan Neisser gonokokkini yuqtiradi…”
- **Ochiq savollar:** `koronavirus` (virus ma’nosida) va kasallik tashuvchisi (`chivin`, `kana`) PATHOGEN ga kiradimi — tasdiqlashda hal qilinishi kerak.

## 2. BIO_SUBSTANCE — organizmdagi biologik modda

- **Ta’rif:** organizmda hosil bo‘ladigan yoki aylanadigan gormon, ferment, oqsil, metabolit va laborator ko‘rsatkich moddasi, dori sifatida ishlatilmagan holatda (`insulin` tabiiy gormon ma’nosida, `gemoglobin`, `bilirubin`, `kreatinin`, `angiotenzin`).
- **Nega kerak:** topshiriq “insulin tabiiy gormon ma’nosida MEDICINE emas” deydi; hozir bunday holatlar teglanmay qolmoqda (insulin so‘zining 51 ta teglanmagan uchrashi — gormon ma’nosi yoki noaniq holat — va boshqa moddalar). Alohida teg dori va gormon farqini aniq saqlaydi va tekshiruv ro‘yxatidagi insulin holatlarini kamaytiradi.
- **Mavjud toifalardan farqi:** MEDICINE — tashqaridan davolash uchun beriladigan modda; ANATOMY — tuzilma (a’zo, to‘qima, hujayra), modda emas; TEST — tekshiruv usuli, o‘lchanadigan moddaning o‘zi emas.
- **Haqiqiy misollar:**
  - `uzwiki-625136` [43:50] `insulin` — “Qandli diabet, qand kasalligi — organizmda insulin tanqisligi va moddalar almashinuvi buzilishi…”
  - `uzwiki-748682` [1001:1015] `gemoglobinning` — “…qora tanlilarining 0,3-1% i qonida gemoglobinning anormal S turi boʻladi.”
  - `uzwiki-729329` [1183:1192] `bilirubin` — “…(ALT ASTga qaraganda ancha baland), bilirubin va ishqoriy fosfataza miqdorining ancha oshishi…”
  - `uzwiki-734111` [3389:3398] `kreatinin` — “…metforminning buyrak klirensi kreatinin klirensini pasayishiga proporsional ravishda…”
  - `uzwiki-730437` [6826:6840] `angiotenzin II` — “Angiotenzin I va angiotenzin II farqlanadi…”
- **Ochiq savollar:** `glyukoza` (qondagi qand) va `xolesterin` ham shu tegga kiradimi; `adrenalin` dori va gormon sifatida qanday ajratiladi.

## Holat

| Taklif | Holat | Qo‘llangan yozuvlar |
|---|---|---|
| PATHOGEN | taklif, tasdiq kutilmoqda | 0 |
| BIO_SUBSTANCE | taklif, tasdiq kutilmoqda | 0 |
