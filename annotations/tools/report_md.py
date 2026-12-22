"""quality_report.json + tools/quality_notes.md -> quality_report.md"""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
ANN = os.path.abspath(os.path.join(HERE, ".."))
q = json.load(open(os.path.join(ANN, "quality_report.json"), encoding="utf-8"))
tag = json.load(open(os.path.join(ANN, "tagset.json"), encoding="utf-8"))
L = []
L.append("# Sifat hisoboti\n")
L.append(f"- **Tegset versiyasi:** `{q['tegset_versiyasi']}` (toifalar: {', '.join(tag['labels'])})")
L.append(f"- **Manba:** {q['manba']}")
L.append(f"- **Annotatsiya turi:** {q['annotatsiya_turi']}")
L.append(f"- **Hisobot yaratilgan:** {q['yaratilgan']}")
L.append(f"- **Holat:** {'barcha ' + str(q['yozuvlar']['annotatsiya']) + ' yozuv teglandi' if q['yozuvlar']['annotatsiya'] == q['yozuvlar']['manba'] else 'TUGALLANMAGAN'}; avtomatik tekshiruvlar: {'hammasi o‘tdi' if q['hammasi_otdi'] else 'XATO BOR'}\n")
L.append("## Umumiy ko‘rsatkichlar\n")
L.append("| Ko‘rsatkich | Qiymat |\n|---|---|")
L.append(f"| Manba yozuvlari | {q['yozuvlar']['manba']} |")
L.append(f"| Annotatsiya yozuvlari | {q['yozuvlar']['annotatsiya']} |")
L.append(f"| Obyektlar jami | {q['obyektlar_jami']} |")
L.append(f"| Tegsiz qolgan yozuvlar | {q['yozuvlar']['tegsiz']} |")
L.append(f"| Bahsli holatlar (tekshiruv ro‘yxati) | {q['bahsli_holatlar']['jami']} |\n")
L.append("## Toifa bo‘yicha teglar soni\n")
L.append("| Toifa | Obyektlar |\n|---|---|")
for k, v in q["toifa_boyicha"].items():
    L.append(f"| {k} | {v} |")
L.append("\n## Mavzu (fayl) bo‘yicha\n")
labs = list(q["toifa_boyicha"].keys())
L.append("| Fayl | Yozuvlar | Obyektlar | Tegsiz | " + " | ".join(labs) + " |")
L.append("|---|---|---|---|" + "---|" * len(labs))
for t, d in q["mavzu_boyicha"].items():
    L.append(f"| {t} | {d['yozuvlar']} | {d['obyektlar']} | {d['tegsiz_yozuvlar']} | " + " | ".join(str(d['toifalar'].get(k, 0)) for k in labs) + " |")
L.append("\n## Bahsli holatlar\n")
L.append("| Sabab | Soni |\n|---|---|")
for k, v in q["bahsli_holatlar"]["sabab_boyicha"].items():
    L.append(f"| {k} | {v} |")
L.append("\n| Qaror | Soni |\n|---|---|")
for k, v in q["bahsli_holatlar"]["qaror_boyicha"].items():
    L.append(f"| {k} | {v} |")
L.append("\nTo‘liq ro‘yxat: `review_list.jsonl` (har bir yozuvda kontekst, nomzod teglar, sabab va qaror).\n")
L.append("## Avtomatik tekshiruvlar (`tools/validate.py`)\n")
names = {
    "manba_fayllari_ozgarmagan": "Manba fayllari (tibbiy-korpus-100k/) baytma-bayt o‘zgarmagan (SHA-256)",
    "yozuvlar_soni_mos": "Annotatsiya yozuvlari soni manba bilan mos (har fayl va jami)",
    "id_yagona": "ID lar yagona",
    "id_toplami_manba_bilan_bir_xil": "ID to‘plami manba va metadata.csv bilan bir xil",
    "id_manbada_bor": "Har bir annotatsiya ID si manbada bor",
    "matn_ozgarmagan": "text maydoni manbadagi bilan aynan bir xil",
    "sha256_mos": "text ning SHA-256 qiymati manba sha256 maydoni va metadata.csv bilan mos",
    "boshqa_maydonlar_ozgarmagan": "Boshqa barcha maydonlar va ularning tartibi o‘zgarmagan (faqat entities qo‘shilgan)",
    "entities_royxat": "Har bir yozuvda entities ro‘yxati bor",
    "obyekt_maydonlari": "Har bir obyektda faqat start, end, label, text",
    "teg_tegsetdan": "Teglar faqat amaldagi tegsetdan",
    "ofset_chegarasi": "0 ≤ start < end ≤ len(text)",
    "text_start_end_teng": "text[start:end] == obyekt matni",
    "chekka_bosh_joy_yoq": "Obyekt chekkasida bo‘sh joy yo‘q",
    "ustma_ust_yoq": "Obyektlar ustma-ust tushmaydi",
    "obyektlar_tartiblangan": "Obyektlar start bo‘yicha tartiblangan",
    "ustki_indekslar_saqlangan": "Ustki indeks belgilari (¹²³…) soni manba bilan bir xil",
    "tekshiruv_royxati_ofsetlari": "Tekshiruv ro‘yxatidagi ofsetlar matnga mos",
}
L.append("| Tekshiruv | Natija |\n|---|---|")
for k, v in q["tekshiruvlar"].items():
    L.append(f"| {names.get(k, k)} | {'✅ o‘tdi' if v else '❌ xato'} |")
if q["xatolar"]:
    L.append("\nXatolar: `quality_report.json` → `xatolar`.")
u = q["ustki_indeksli_obyektlar"]
if u["manbadagi_ustki_indeks_belgilari"]:
    L.append(f"\nUstki indeksli obyektlar: {u['soni']} ta (masalan: {', '.join('`' + x + '`' for x in u['misollar'][:8])}). "
             f"Ustki indeks belgilari: manbada {u['manbadagi_ustki_indeks_belgilari']}, annotatsiyada {u['annotatsiyadagi']}.")
notes = os.path.join(HERE, "quality_notes.md")
if os.path.exists(notes):
    L.append("\n" + open(notes, encoding="utf-8").read())
open(os.path.join(ANN, "quality_report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("written")
