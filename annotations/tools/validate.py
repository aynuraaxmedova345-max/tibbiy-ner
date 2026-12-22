"""Annotatsiyani avtomatik tekshirish va sifat hisobotini yaratish.

Tekshiruvlar: yozuvlar soni, ID yagonaligi, matn va SHA-256 o'zgarmaganligi, boshqa maydonlar
o'zgarmaganligi, teglar amaldagi tegsetdan ekanligi, ofsetlar (text[start:end] == text),
ustma-ust tushmaslik, manba fayllar xeshi, tekshiruv ro'yxati ofsetlari, ustki indekslar.
Foydalanish: python annotations/tools/validate.py
"""
import os, sys, json, glob, hashlib, csv, collections, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
CFG = json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))
SRC = os.path.join(ROOT, CFG["corpus_dir"])
ANN = os.path.join(ROOT, "annotations")
TAGSET = json.load(open(os.path.join(ANN, "tagset.json"), encoding="utf-8"))
LABELS = set(TAGSET["labels"].keys())
SUP = set("⁰¹²³⁴⁵⁶⁷⁸⁹")


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def main():
    checks = collections.OrderedDict()
    errors = collections.defaultdict(list)
    plan = json.load(open(os.path.join(ANN, "work", "batch_plan.json"), encoding="utf-8"))
    # manba fayllari o'zgarmagan
    cur = {os.path.basename(p): hashlib.sha256(open(p, "rb").read()).hexdigest() for p in sorted(glob.glob(os.path.join(SRC, "*")))}
    checks["manba_fayllari_ozgarmagan"] = cur == plan["source_files"]
    if cur != plan["source_files"]:
        errors["manba_fayllari_ozgarmagan"].append({"oldin": plan["source_files"], "hozir": cur})
    meta = {}
    mpath = os.path.join(SRC, "metadata.csv")
    if os.path.exists(mpath):
        for row in csv.DictReader(open(mpath, encoding="utf-8-sig")):
            meta[row["id"]] = row
    src_n = ann_n = 0
    ids = []
    label_counts = collections.Counter()
    per_topic = collections.OrderedDict()
    no_ent = []
    n_ent = 0
    sup_src = sup_ann = 0
    sup_entities = []
    per_file_ok = True
    for f in sorted(glob.glob(os.path.join(SRC, "*.jsonl"))):
        name = os.path.basename(f)
        topic = name[:-6]
        src = [json.loads(l) for l in open(f, encoding="utf-8")]
        ap = os.path.join(ANN, name)
        ann = [json.loads(l) for l in open(ap, encoding="utf-8")] if os.path.exists(ap) else []
        src_n += len(src)
        ann_n += len(ann)
        if len(src) != len(ann):
            per_file_ok = False
            errors["yozuvlar_soni_mos"].append({"fayl": name, "manba": len(src), "annotatsiya": len(ann)})
        tc = collections.Counter()
        tz = 0
        sm = {r["id"]: r for r in src}
        for a in ann:
            rid = a.get("id")
            ids.append(rid)
            s = sm.get(rid)
            if s is None:
                errors["id_manbada_bor"].append(rid)
                continue
            if a["text"] != s["text"]:
                errors["matn_ozgarmagan"].append(rid)
            h = sha(a["text"])
            if h != s.get("sha256") or (meta and meta.get(rid, {}).get("sha256") != h):
                errors["sha256_mos"].append(rid)
            extra = [k for k in a if k not in s and k != "entities"]
            if list(k for k in a if k != "entities") != list(s.keys()) or any(a[k] != s[k] for k in s) or extra:
                errors["boshqa_maydonlar_ozgarmagan"].append(rid)
            sup_src += sum(1 for c in s["text"] if c in SUP)
            sup_ann += sum(1 for c in a["text"] if c in SUP)
            ents = a.get("entities")
            if not isinstance(ents, list):
                errors["entities_royxat"].append(rid)
                continue
            if not ents:
                no_ent.append(rid)
                tz += 1
            last = -1
            for e in sorted(ents, key=lambda e: (e["start"], e["end"])):
                if set(e.keys()) != {"start", "end", "label", "text"}:
                    errors["obyekt_maydonlari"].append([rid, e])
                if e["label"] not in LABELS:
                    errors["teg_tegsetdan"].append([rid, e["label"]])
                if not (isinstance(e["start"], int) and isinstance(e["end"], int) and 0 <= e["start"] < e["end"] <= len(a["text"])):
                    errors["ofset_chegarasi"].append([rid, e])
                    continue
                if a["text"][e["start"]:e["end"]] != e["text"]:
                    errors["text_start_end_teng"].append([rid, e])
                if e["text"] != e["text"].strip():
                    errors["chekka_bosh_joy_yoq"].append([rid, e])
                if e["start"] < last:
                    errors["ustma_ust_yoq"].append([rid, e])
                last = max(last, e["end"])
                if any(c in SUP for c in e["text"]):
                    sup_entities.append(e["text"])
                label_counts[e["label"]] += 1
                tc[e["label"]] += 1
                n_ent += 1
            if ents != sorted(ents, key=lambda e: (e["start"], e["end"])):
                errors["obyektlar_tartiblangan"].append(rid)
        per_topic[topic] = {"yozuvlar": len(ann), "obyektlar": sum(tc.values()), "tegsiz_yozuvlar": tz, "toifalar": dict(sorted(tc.items()))}
    checks["yozuvlar_soni_mos"] = per_file_ok and src_n == ann_n == plan["total_records"]
    checks["id_yagona"] = len(ids) == len(set(ids))
    if len(ids) != len(set(ids)):
        errors["id_yagona"] = [k for k, v in collections.Counter(ids).items() if v > 1]
    checks["id_toplami_manba_bilan_bir_xil"] = set(ids) == set(sum((b["ids"] for b in plan["batches"]), [])) and (not meta or set(ids) == set(meta))
    for k in ["id_manbada_bor", "matn_ozgarmagan", "sha256_mos", "boshqa_maydonlar_ozgarmagan", "entities_royxat", "obyekt_maydonlari",
              "teg_tegsetdan", "ofset_chegarasi", "text_start_end_teng", "chekka_bosh_joy_yoq", "ustma_ust_yoq", "obyektlar_tartiblangan"]:
        checks[k] = not errors.get(k)
    checks["ustki_indekslar_saqlangan"] = sup_src == sup_ann
    # tekshiruv ro'yxati
    rv = [json.loads(l) for l in open(os.path.join(ANN, "review_list.jsonl"), encoding="utf-8")] if os.path.exists(os.path.join(ANN, "review_list.jsonl")) else []
    texts = {}
    for f in sorted(glob.glob(os.path.join(ANN, "*.jsonl"))):
        if os.path.basename(f) == "review_list.jsonl":
            continue
        for l in open(f, encoding="utf-8"):
            r = json.loads(l)
            texts[r["id"]] = r["text"]
    bad_rv = [x for x in rv if x["id"] not in texts or texts[x["id"]][x["start"]:x["end"]] != x["text"]]
    checks["tekshiruv_royxati_ofsetlari"] = not bad_rv
    if bad_rv:
        errors["tekshiruv_royxati_ofsetlari"] = bad_rv[:20]
    report = {
        "yaratilgan": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
        "tegset_versiyasi": TAGSET["version"],
        "annotatsiya_turi": "AI (lug'at + kontekst qoidalari) annotatsiyasi; mustaqil ekspert tomonidan tasdiqlanmagan; oltin standart emas",
        "manba": plan.get("source_note", ""),
        "yozuvlar": {"manba": src_n, "annotatsiya": ann_n, "tegsiz": len(no_ent), "tegsiz_idlar": no_ent},
        "obyektlar_jami": n_ent,
        "toifa_boyicha": {k: label_counts.get(k, 0) for k in TAGSET["labels"]},
        "mavzu_boyicha": per_topic,
        "bahsli_holatlar": {"jami": len(rv), "sabab_boyicha": dict(collections.Counter(x["reason"] for x in rv).most_common()),
                            "qaror_boyicha": dict(collections.Counter(x["decision"].split(" (")[0].split(":")[0] for x in rv).most_common())},
        "ustki_indeksli_obyektlar": {"soni": len(sup_entities), "manbadagi_ustki_indeks_belgilari": sup_src,
                                    "annotatsiyadagi": sup_ann, "misollar": sup_entities[:15]},
        "tekshiruvlar": checks,
        "hammasi_otdi": all(checks.values()),
        "xatolar": {k: v[:20] for k, v in errors.items() if v},
    }
    json.dump(report, open(os.path.join(ANN, "quality_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({"checks": checks, "labels": report["toifa_boyicha"], "entities": n_ent, "no_entity_records": len(no_ent),
                      "review": len(rv)}, ensure_ascii=False, indent=1))
    return report


if __name__ == "__main__":
    r = main()
    sys.exit(0 if r["hammasi_otdi"] else 1)
