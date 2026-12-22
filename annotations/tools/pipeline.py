"""Partiyalar bo'yicha annotatsiya va hisobot.

Foydalanish (loyiha ildizidan):
  python annotations/tools/pipeline.py init            # partiyalar rejasi va manba xeshlari
  python annotations/tools/pipeline.py batch N         # N-partiyani teglash + hisobot
  python annotations/tools/pipeline.py assemble        # barcha partiyalar tugagach, mavzu fayllarini yig'ish
Manba fayllari faqat o'qiladi.
"""
import sys, os, json, glob, hashlib, importlib, datetime, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
CFG = json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))
SRC = os.path.join(ROOT, CFG["corpus_dir"])
ANN = os.path.join(ROOT, "annotations")
WORK = os.path.join(ANN, "work")
sys.path.insert(0, HERE)
annot = importlib.import_module(CFG["annotator"])
TAGSET = json.load(open(os.path.join(ANN, "tagset.json"), encoding="utf-8"))


def now():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def source_records():
    out = []
    for f in sorted(glob.glob(os.path.join(SRC, "*.jsonl"))):
        topic = os.path.basename(f)[:-6]
        with open(f, encoding="utf-8") as fh:
            for line in fh:
                out.append((topic, json.loads(line)))
    return out


def init():
    os.makedirs(WORK, exist_ok=True)
    recs = source_records()
    bs = CFG["batch_size"]
    plan = {"created_at": now(), "tagset_version": TAGSET["version"], "batch_size": bs, "total_records": len(recs),
            "source_files": {os.path.basename(p): sha_file(p) for p in sorted(glob.glob(os.path.join(SRC, "*")))},
            "batches": []}
    for b in range(0, len(recs), bs):
        plan["batches"].append({"batch": b // bs + 1, "ids": [r["id"] for _, r in recs[b:b + bs]]})
    plan.update(CFG.get("source_info", {}))
    json.dump(plan, open(os.path.join(WORK, "batch_plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log = os.path.join(ANN, "progress_report.md")
    with open(log, "w", encoding="utf-8") as fh:
        fh.write("# Teglash jarayoni hisoboti\n\n")
        fh.write(f"Tegset: `{TAGSET['version']}`. Jami manba yozuvlari: {len(recs)}. Partiya hajmi: {bs} yozuv, "
                 f"partiyalar soni: {len(plan['batches'])}.\n\n")
        fh.write("| Partiya | Vaqt (UTC) | Partiyadagi yozuvlar | Obyektlar | Tekshiruvga | Jami teglangan | Qolgan | Holat |\n")
        fh.write("|---|---|---|---|---|---|---|---|\n")
    print("plan:", len(plan["batches"]), "batches")


def run_batch(n):
    plan = json.load(open(os.path.join(WORK, "batch_plan.json"), encoding="utf-8"))
    ids = set(plan["batches"][n - 1]["ids"])
    recs = [(t, r) for t, r in source_records() if r["id"] in ids]
    out, rev = [], []
    nent = 0
    for topic, r in recs:
        text = r["text"]
        if CFG.get("title_field"):
            ents, review = annot.annotate(text, r.get(CFG["title_field"]))
        else:
            ents, review = annot.annotate(text)
        rr = dict(r)
        rr["entities"] = [e for e, _ in ents]
        nent += len(rr["entities"])
        out.append({"topic": topic, "record": rr})
        for x in review:
            a, b = x["start"], x["end"]
            rev.append({"id": r["id"], "topic": topic, "batch": n, **x,
                        "context": text[max(0, a - 60):a] + "[[" + text[a:b] + "]]" + text[b:b + 60]})
    with open(os.path.join(WORK, f"batch_{n:02d}.jsonl"), "w", encoding="utf-8") as fh:
        for o in out:
            fh.write(json.dumps(o, ensure_ascii=False) + "\n")
    with open(os.path.join(WORK, f"review_{n:02d}.jsonl"), "w", encoding="utf-8") as fh:
        for x in rev:
            fh.write(json.dumps(x, ensure_ascii=False) + "\n")
    done = sum(1 for k in range(1, len(plan["batches"]) + 1) if os.path.exists(os.path.join(WORK, f"batch_{k:02d}.jsonl")))
    tagged = sum(len(plan["batches"][k - 1]["ids"]) for k in range(1, len(plan["batches"]) + 1)
                 if os.path.exists(os.path.join(WORK, f"batch_{k:02d}.jsonl")))
    remaining = plan["total_records"] - tagged
    status = "yakunlandi" if remaining == 0 else "davom etmoqda"
    with open(os.path.join(ANN, "progress_report.md"), "a", encoding="utf-8") as fh:
        fh.write(f"| {n} | {now()} | {len(out)} | {nent} | {len(rev)} | {tagged} | {remaining} | {status} |\n")
    print(f"batch {n}: records={len(out)} entities={nent} review={len(rev)} tagged_total={tagged} remaining={remaining}")


def assemble():
    plan = json.load(open(os.path.join(WORK, "batch_plan.json"), encoding="utf-8"))
    missing = [k for k in range(1, len(plan["batches"]) + 1) if not os.path.exists(os.path.join(WORK, f"batch_{k:02d}.jsonl"))]
    if missing:
        sys.exit(f"partiyalar tugamagan: {missing}")
    by_id = {}
    for k in range(1, len(plan["batches"]) + 1):
        for line in open(os.path.join(WORK, f"batch_{k:02d}.jsonl"), encoding="utf-8"):
            o = json.loads(line)
            by_id[o["record"]["id"]] = o["record"]
    for f in sorted(glob.glob(os.path.join(SRC, "*.jsonl"))):
        name = os.path.basename(f)
        with open(f, encoding="utf-8") as fh, open(os.path.join(ANN, name), "w", encoding="utf-8") as out:
            for line in fh:
                r = json.loads(line)
                out.write(json.dumps(by_id[r["id"]], ensure_ascii=False) + "\n")
    with open(os.path.join(ANN, "review_list.jsonl"), "w", encoding="utf-8") as out:
        for k in range(1, len(plan["batches"]) + 1):
            for line in open(os.path.join(WORK, f"review_{k:02d}.jsonl"), encoding="utf-8"):
                out.write(line)
        mr = os.path.join(HERE, "manual_review.jsonl")
        if os.path.exists(mr):
            for line in open(mr, encoding="utf-8"):
                x = json.loads(line)
                t = by_id[x["id"]]["text"]
                a = t.find(x["text"])
                assert a >= 0, x
                b = a + len(x["text"])
                x.update({"start": a, "end": b, "context": t[max(0, a - 60):a] + "[[" + t[a:b] + "]]" + t[b:b + 60]})
                out.write(json.dumps(x, ensure_ascii=False) + "\n")
    with open(os.path.join(ANN, "progress_report.md"), "a", encoding="utf-8") as fh:
        fh.write(f"\n{now()}: barcha {len(plan['batches'])} partiya tugadi; mavzu fayllari `annotations/` ga yig'ildi. "
                 "Bu AI annotatsiyasi; mustaqil ekspert tomonidan tasdiqlanmagan.\n")
    print("assembled", len(by_id))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "init":
        init()
    elif cmd == "batch":
        run_batch(int(sys.argv[2]))
    elif cmd == "assemble":
        assemble()
