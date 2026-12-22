"""Değerlendirme: arama çalıştırma, etiket havuzu, metrikler, anlamlılık testi.

İki soru seti:
  clinical  eval/queries_clinical.tsv  (qid, category, query_tr, query_en)
            Alaka paragraf düzeyinde, eval/qrels_clinical.tsv'den (qid, para_id, rel).
  synth     eval/queries_synth.tsv     (qid, doc_id, query_tr, query_en)
            Her soru belirli bir makalenin özetinden yazıldı; o makaleden bir paragraf
            gelirse isabet (makale düzeyi, etiket gerekmez).

Alt komutlar:
  python src/evaluate.py run    --set clinical     # eval/runs/ altına ilk 10 sonuçlar
  python src/evaluate.py pool   --set clinical     # eval/pool_clinical.csv (etiketlenecek)
  python src/evaluate.py batches                   # eval/label/Cxx.txt: karıştırılmış, kör
  python src/evaluate.py qrels                     # eval/label/judgments.tsv -> qrels_clinical.tsv
  python src/evaluate.py score  --set clinical     # eval/results_clinical.md
  python src/evaluate.py check                     # eval/vet_check.xlsx: veterinere kör örneklem
  python src/evaluate.py kappa                     # veteriner ile uyum (Cohen's kappa)
"""
import argparse
import csv
import itertools
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent))
EVAL = ROOT / "eval"
K = 10

# Hangi yöntem hangi dilde çalışır. EN sorguda çeviri adımı yok: bm25_mt == bm25, atlanır.
RUNS = [
    ("bm25", "tr"), ("bm25_mt", "tr"), ("dense", "tr"), ("hybrid", "tr"), ("hybrid_rr", "tr"),
    ("bm25", "en"), ("dense", "en"), ("hybrid", "en"), ("hybrid_rr", "en"),
]


def load_queries(qset):
    return pd.read_csv(EVAL / f"queries_{qset}.tsv", sep="\t", dtype=str)


def run_file(qset, method, lang):
    return EVAL / "runs" / f"{qset}_{method}_{lang}.tsv"


# ------------------------------------------------------------------ run
def cmd_run(args):
    from search import Searcher

    s = Searcher(index_dir=args.index_dir, paragraphs=args.paragraphs)
    q = load_queries(args.set)
    (EVAL / "runs").mkdir(parents=True, exist_ok=True)
    trans = {}
    only = set(args.only.split(",")) if args.only else None
    lat_file = EVAL / "runs" / f"latency_{args.set}.csv"
    latency = pd.read_csv(lat_file).to_dict("records") if lat_file.exists() else []
    for method, lang in RUNS:
        if only and method not in only:
            continue
        out = run_file(args.set, method, lang)
        if out.exists() and not args.force:
            print(f"var: {out.name}")
            continue
        # Isınma: modellerin yüklenmesi süreye katılmasın. Çeviri önbelleği her yöntem için
        # boşaltılır ki çeviri süresi de ölçülsün.
        s.search("warm-up query", method, K, lang=lang)
        rows, times = [], []
        for _, r in q.iterrows():
            query = r[f"query_{lang}"]
            if hasattr(s, "_mt_cache"):
                s._mt_cache.clear()
            t0 = time.perf_counter()
            hits = s.search(query, method, K, lang=lang)
            times.append(time.perf_counter() - t0)
            for h in hits:
                rows.append((r["qid"], h["rank"], h["para_id"], h["doc_id"], round(h["score"], 5)))
            if lang == "tr" and method in ("bm25_mt", "hybrid", "hybrid_rr"):
                trans[r["qid"]] = s.translate(query, "tr")
        pd.DataFrame(rows, columns=["qid", "rank", "para_id", "doc_id", "score"]).to_csv(
            out, sep="\t", index=False)
        latency = [x for x in latency if (x["method"], x["lang"]) != (method, lang)]
        latency.append({"method": method, "lang": lang, "n": len(times),
                        "mean_s": round(float(np.mean(times)), 4),
                        "p95_s": round(float(np.percentile(times, 95)), 4),
                        "max_s": round(float(np.max(times)), 4)})
        pd.DataFrame(latency).to_csv(lat_file, index=False)
        print(f"yazıldı: {out.name} ({len(rows)} satır, ort. {np.mean(times):.3f} sn/sorgu)")
    if trans and len(trans) == len(q):  # makine çevirileri raporda örnek göstermek için saklanır
        q["query_mt"] = q["qid"].map(trans)
        q.to_csv(EVAL / f"translations_{args.set}.tsv", sep="\t", index=False)


# ------------------------------------------------------------------ pool
def cmd_pool(args):
    q = load_queries(args.set).set_index("qid")
    recs = {}
    for line in open(args.paragraphs, encoding="utf-8"):
        r = json.loads(line)
        recs[r["para_id"]] = r
    missing = [run_file(args.set, m, l).name for m, l in RUNS if not run_file(args.set, m, l).exists()]
    if missing:
        sys.exit(f"eksik çalıştırma: {', '.join(missing)} (havuz 9 koşulun tamamıyla kurulur)")
    pool = {}
    for method, lang in RUNS:
        df = pd.read_csv(run_file(args.set, method, lang), sep="\t", dtype={"qid": str})
        for _, r in df[df["rank"] <= args.depth].iterrows():
            pool.setdefault((r["qid"], r["para_id"]), set()).add(f"{method}_{lang}")
    rows = []
    for (qid, pid), runs in sorted(pool.items()):
        p = recs[pid]
        rows.append({"qid": qid, "query_en": q.loc[qid, "query_en"], "para_id": pid,
                     "title": p["title"], "section": p["section"], "text": p["text"],
                     "n_runs": len(runs), "rel": ""})
    out = EVAL / f"pool_{args.set}.csv"
    pd.DataFrame(rows).to_csv(out, index=False, quoting=csv.QUOTE_ALL)
    per_q = pd.DataFrame(rows).groupby("qid").size()
    print(f"{out.name}: {len(rows)} (soru, paragraf) çifti; soru başına ort. {per_q.mean():.1f}")


# ------------------------------------------------------------------ kör etiketleme
LABEL = EVAL / "label"


def load_narratives(qset):
    """Her sorunun alaka kapsamı (sonuçlar görülmeden önce yazıldı): {qid: metin}."""
    f = EVAL / f"narratives_{qset}.tsv"
    if not f.exists():
        return {}
    return pd.read_csv(f, sep="\t", dtype=str).set_index("qid")["narrative"].to_dict()


def cmd_batches(args):
    """Havuzu soru başına karıştırıp numaralı metin dosyalarına döker (eval/label/Cxx.txt).
    Etiketleyici hangi yöntemin/kaç çalıştırmanın getirdiğini görmez; para_id'ler ayrı
    anahtar dosyasında (key.tsv) durur. Daha önce etiketlenmiş çiftler atlanır."""
    pool = pd.read_csv(EVAL / f"pool_{args.set}.csv", dtype={"qid": str})
    done = set()
    qf = EVAL / f"qrels_{args.set}.tsv"
    if qf.exists():
        done = {(r.qid, r.para_id) for r in pd.read_csv(qf, sep="\t", dtype={"qid": str}).itertuples()}
    pool = pool[[(q, p) not in done for q, p in zip(pool.qid, pool.para_id)]]
    q = load_queries(args.set).set_index("qid")
    narr = load_narratives(args.set)
    LABEL.mkdir(parents=True, exist_ok=True)
    keys = []
    rng = np.random.default_rng(13)
    for qid, g in pool.groupby("qid", sort=True):
        g = g.iloc[rng.permutation(len(g))]
        lines = [f"# {qid} | {q.loc[qid, 'query_en']}", f"# TR: {q.loc[qid, 'query_tr']}",
                 f"# Kapsam: {narr.get(qid, '-')}", ""]
        for n, r in enumerate(g.itertuples(), 1):
            keys.append({"qid": qid, "n": n, "para_id": r.para_id})
            sec = r.section if isinstance(r.section, str) else ""
            lines += [f"[{n}] {r.title} | {sec}", r.text, ""]
        (LABEL / f"{qid}.txt").write_text("\n".join(lines), encoding="utf-8")
    pd.DataFrame(keys).to_csv(LABEL / "key.tsv", sep="\t", index=False)
    print(f"{pool.qid.nunique()} soru, {len(keys)} çift -> {LABEL}")


def cmd_qrels(args):
    """eval/label/judgments.tsv (qid <TAB> alakalı numaralar, virgülle) -> qrels.
    Anahtardaki her çift için: numara listede ise 1, değilse 0."""
    key = pd.read_csv(LABEL / "key.tsv", sep="\t", dtype={"qid": str})
    judged = {}
    for line in open(LABEL / "judgments.tsv", encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        qid, nums = (line.rstrip("\n").split("\t") + [""])[:2]
        judged[qid] = {int(x) for x in nums.replace(" ", "").split(",") if x}
    for qid, nums in judged.items():
        bad = nums - set(key[key.qid == qid].n)
        assert not bad, f"{qid}: anahtarda olmayan numara {sorted(bad)}"
    rows = [{"qid": r.qid, "para_id": r.para_id, "rel": int(r.n in judged[r.qid])}
            for r in key.itertuples() if r.qid in judged]
    new = pd.DataFrame(rows)
    qf = EVAL / f"qrels_{args.set}.tsv"
    if qf.exists():
        old = pd.read_csv(qf, sep="\t", dtype={"qid": str})
        new = pd.concat([old, new]).drop_duplicates(["qid", "para_id"], keep="last")
    new.sort_values(["qid", "para_id"]).to_csv(qf, sep="\t", index=False)
    missing = sorted(set(key.qid) - set(judged))
    print(f"{qf.name}: {len(new)} çift, {int(new.rel.sum())} alakalı; "
          f"etiketsiz soru: {', '.join(missing) or 'yok'}")


# ------------------------------------------------------------------ metrikler
def rels_for(qset, df_run):
    """Her (qid, rank) için alaka 0/1 vektörü."""
    if qset == "synth":
        target = load_queries(qset).set_index("qid")["doc_id"]
        return lambda qid, d: [int(x == target[qid]) for x in d["doc_id"]], None
    qrels = pd.read_csv(EVAL / f"qrels_{qset}.tsv", sep="\t", dtype={"qid": str})
    rel = {(r.qid, r.para_id): int(r.rel) for r in qrels.itertuples()}
    n_rel = qrels[qrels.rel > 0].groupby("qid").size().to_dict()
    return lambda qid, d: [rel.get((qid, p), 0) for p in d["para_id"]], n_rel


def p_at(r, k):
    return sum(r[:k]) / k


def mrr(r, k=K):
    for i, x in enumerate(r[:k]):
        if x:
            return 1 / (i + 1)
    return 0.0


def ndcg(r, k=K, n_rel=None):
    dcg = sum(x / math.log2(i + 2) for i, x in enumerate(r[:k]))
    ideal = [1] * min(k, n_rel if n_rel is not None else sum(r))
    idcg = sum(1 / math.log2(i + 2) for i in range(len(ideal)))
    return dcg / idcg if idcg else 0.0


def per_query_scores(qset):
    """{(method, lang): DataFrame(qid -> metrikler)}"""
    qids = load_queries(qset)["qid"].tolist()
    out = {}
    for method, lang in RUNS:
        f = run_file(qset, method, lang)
        if not f.exists():
            continue
        run = pd.read_csv(f, sep="\t", dtype={"qid": str}).sort_values(["qid", "rank"])
        get_rel, n_rel = rels_for(qset, run)
        rows = []
        for qid in qids:
            d = run[run.qid == qid]
            r = get_rel(qid, d) if len(d) else []
            r = r + [0] * (K - len(r))
            row = {"qid": qid, "MRR@10": mrr(r)}
            if qset == "synth":
                row["Hit@1"] = float(r[0] == 1)
                row["Hit@10"] = float(any(r[:K]))
            else:
                row["P@5"] = p_at(r, 5)
                row["nDCG@10"] = ndcg(r, K, (n_rel or {}).get(qid, 0))
            rows.append(row)
        out[(method, lang)] = pd.DataFrame(rows).set_index("qid")
    return out


def cmd_score(args):
    from scipy.stats import wilcoxon

    scores = per_query_scores(args.set)
    metrics = list(next(iter(scores.values())).columns)
    main_metric = "MRR@10"

    # 1) Yöntem × dil tablosu
    table = []
    for (method, lang), df in scores.items():
        table.append({"Yöntem": method, "Dil": lang.upper(), **df.mean().round(3).to_dict()})
    table = pd.DataFrame(table)

    # 2) Eşleştirilmiş Wilcoxon: aynı dilde yöntem çiftleri + aynı yöntemde TR vs EN
    tests = []
    pairs = [(a, b) for a, b in itertools.combinations(scores, 2)
             if a[1] == b[1] or a[0] == b[0]]
    for a, b in pairs:
        x, y = scores[a][main_metric], scores[b][main_metric]
        if np.allclose(x, y):
            p = 1.0
        else:
            p = wilcoxon(x, y, zero_method="zsplit").pvalue
        tests.append({"A": f"{a[0]} ({a[1].upper()})", "B": f"{b[0]} ({b[1].upper()})",
                      f"{main_metric} A": round(x.mean(), 3), f"{main_metric} B": round(y.mean(), 3),
                      "p": p})
    tests = pd.DataFrame(tests)
    n_tests = len(tests)
    tests["anlamlı (Holm)"] = holm(tests["p"].tolist())
    tests.to_csv(EVAL / f"tests_{args.set}.csv", index=False)
    tests["p"] = tests["p"].map(lambda v: "<0.0001" if v < 1e-4 else f"{v:.4f}")

    out = EVAL / f"results_{args.set}.md"
    n_q = len(load_queries(args.set))
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"# Sonuçlar: {args.set} ({n_q} soru)\n\n")
        f.write(table.to_markdown(index=False) + "\n\n")
        f.write(f"## Eşleştirilmiş Wilcoxon testi ({main_metric}, {n_tests} karşılaştırma, "
                f"Holm düzeltmesi, α=0.05)\n\n")
        f.write(tests.to_markdown(index=False) + "\n")
    table.to_csv(EVAL / f"results_{args.set}.csv", index=False)
    for (method, lang), df in scores.items():
        df.to_csv(EVAL / "runs" / f"perquery_{args.set}_{method}_{lang}.csv")
    print(table.to_string(index=False))
    print(f"\n-> {out}")


def holm(pvals, alpha=0.05):
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    res = [False] * len(pvals)
    for rank, i in enumerate(order):
        if pvals[i] <= alpha / (len(pvals) - rank):
            res[i] = True
        else:
            break
    return ["evet" if r else "hayır" for r in res]

# ------------------------------------------------------------------ insan kontrolü
VET_FILE = EVAL / "vet_check.xlsx"
ANS = "Alakalı mı? (1/0)"
GUIDE = [
    ("h", "Temel soru"),
    ("p", "Bu paragraf, soruyu soran veteriner hekime soruyla doğrudan ilgili ve kullanılabilir "
          "bilgi veriyor mu?"),
    ("h", "1 = Alakalı (üçü birlikte)"),
    ("b", "Paragraf sorunun konusunu (hastalık, durum, tanı, tedavi, risk faktörü, ilaç vb.) ele alıyor."),
    ("b", "Soruda bir hayvan türü varsa paragraf o türle ilgili (ya da o türü de kapsayan bir "
          "karşılaştırma veya derleme)."),
    ("b", "Soruya kısmen de olsa doğrudan katkı sağlayan bir bilgi içeriyor: bulgu, oran, öneri, "
          "tanı ölçütü, mekanizma, yöntem karşılaştırması."),
    ("h", "0 = Alakasız"),
    ("b", "Yalnızca kelime ortaklığı var, konu farklı (ör. soru köpekte pankreatit, paragraf pankreas tümörü)."),
    ("b", "Konu doğru ama tür yanlış (ör. soru kedilerde astım, paragraf yalnızca atlarda astım)."),
    ("b", "Konu doğru ama paragraf soruya bilgi katmayan yöntemsel ayrıntı içeriyor (örnek toplama, "
          "istatistik yazılımı, etik onay, cihaz ayarları)."),
    ("b", "Makalenin başlığı alakalı, ama paragrafın kendisi soruyla ilgili bilgi içermiyor."),
    ("h", "Kurallar"),
    ("b", "Karar paragraf metnine göre verilir; makale başlığı yalnızca bağlam (tür, konu) içindir."),
    ("b", "Kararsız kalırsanız: \"Bu paragrafı okuyan hekim sorusu hakkında yeni ve doğru bir şey "
          "öğrenir mi?\" Evetse 1."),
    ("b", "Paragrafların hangi arama yöntemiyle bulunduğu ve diğer etiketleyicinin (yapay zekâ) "
          "kararları bu dosyada yer almaz."),
]


def cmd_check(args):
    """Etiketlenmiş havuzdan veterinere gidecek kör örneklem -> eval/vet_check.xlsx.
    Birincil etiketlerden eşit sayıda 1 ve 0 seçilir (tabakalı); etiketler dosyada yer almaz.
    eval/label/examples.json varsa (qid, para_id, rel, reason) talimat sayfasında örnek olarak
    gösterilir; örnekler örneklemden hariç tutulur."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    q = load_queries("clinical").set_index("qid")
    qrels = pd.read_csv(EVAL / "qrels_clinical.tsv", sep="\t", dtype={"qid": str})
    recs = {}
    for line in open(args.paragraphs, encoding="utf-8"):
        r = json.loads(line)
        recs[r["para_id"]] = r
    ex_file = LABEL / "examples.json"
    examples = json.load(open(ex_file, encoding="utf-8")) if ex_file.exists() else []
    ex_keys = {(e["qid"], e["para_id"]) for e in examples}
    pool = qrels[[(a, b) not in ex_keys for a, b in zip(qrels.qid, qrels.para_id)]]
    half = args.n // 2
    pos = pool[pool.rel > 0].sample(min(half, int((pool.rel > 0).sum())), random_state=7)
    neg = pool[pool.rel == 0].sample(args.n - len(pos), random_state=7)
    sample = pd.concat([pos, neg]).sample(frac=1, random_state=7)  # karıştır

    font = Font(name="Arial", size=10)
    bold = Font(name="Arial", size=10, bold=True)
    wrap = Alignment(wrap_text=True, vertical="top")
    yellow = PatternFill("solid", fgColor="FFFF00")
    wb = Workbook()

    # --- Talimat
    ws = wb.active
    ws.title = "Talimat"
    ws.column_dimensions["A"].width = 110
    lines = [("t", "Alaka kontrolü: veteriner hekim için talimat"),
             ("p", f"Bu dosyada {len(sample)} (soru, paragraf) çifti var. Her satırda bir klinik soru "
                   "ve açık erişimli bir veteriner makalesinden alınmış bir paragraf bulunur."),
             ("p", f"Lütfen yalnızca 'Etiketleme' sayfasındaki sarı '{ANS}' sütununu doldurun: "
                   "1 = alakalı, 0 = alakasız. İsterseniz 'Not' sütununa kısa bir açıklama "
                   "yazabilirsiniz. Diğer hücreleri değiştirmeyin, satırları silmeyin."),
             ("p", "Her sorunun neyi kapsadığı 'Soru kapsamları' sayfasında yazılıdır ('Soru no' "
                   "ile eşleşir); kararınızı bu kapsama ve aşağıdaki ölçütlere göre verin. Bir "
                   "kapsam tanımına katılmıyorsanız 'Not' sütununa yazmanız yeterli."),
             ("p", "")] + GUIDE
    if examples:
        lines += [("h", "Örnekler (etiketlenecek satırlarda yer almaz)")]
        for e in examples:
            lines += [("b", f"Soru: {q.loc[e['qid'], 'query_tr']} ({q.loc[e['qid'], 'query_en']})"),
                      ("p", f"Makale: {recs[e['para_id']]['title']}"),
                      ("p", f"Paragraf: {recs[e['para_id']]['text']}"),
                      ("p", f"Cevap: {e['rel']}. {e['reason']}"), ("p", "")]
    lines += [("p", ""), ("p", "Bitirince dosyayı kaydedip geri gönderin. Teşekkürler!")]
    for i, (kind, text) in enumerate(lines, 1):
        c = ws.cell(row=i, column=1, value=("• " + text) if kind == "b" else text)
        c.font = {"t": Font(name="Arial", size=14, bold=True), "h": bold}.get(kind, font)
        c.alignment = wrap
        if len(text) > 120:
            ws.row_dimensions[i].height = 13.5 * (len(text) // 120 + 1)

    # --- Etiketleme (F sütunu doldurulur; I sütunu gizli birleştirme anahtarı)
    ws = wb.create_sheet("Etiketleme")
    head = ["No", "Soru no", "Soru (TR)", "Question (EN)", "Makale başlığı", ANS, "Paragraf", "Not",
            "para_id"]
    widths = [5, 7, 24, 24, 28, 11, 85, 22, 16]
    for j, (h, w) in enumerate(zip(head, widths), 1):
        c = ws.cell(row=1, column=j, value=h)
        c.font, c.alignment = bold, Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[c.column_letter].width = w
    ws.cell(row=1, column=6).fill = yellow
    for i, r in enumerate(sample.itertuples(), 2):
        p = recs[r.para_id]
        vals = [i - 1, r.qid, q.loc[r.qid, "query_tr"], q.loc[r.qid, "query_en"], p["title"], None,
                p["text"], None, r.para_id]
        for j, v in enumerate(vals, 1):
            c = ws.cell(row=i, column=j, value=v)
            c.font, c.alignment = font, wrap
        ws.cell(row=i, column=6).fill = yellow
        ws.cell(row=i, column=6).alignment = Alignment(horizontal="center", vertical="top")
        ws.row_dimensions[i].height = max(40, 13 * (len(p["text"]) // 95 + 1))
    dv = DataValidation(type="list", formula1='"1,0"', allow_blank=True, showErrorMessage=True,
                        errorTitle="Geçersiz değer", error="Lütfen yalnızca 1 ya da 0 girin.")
    ws.add_data_validation(dv)
    dv.add(f"F2:F{len(sample) + 1}")
    ws.freeze_panes = "C2"
    ws.column_dimensions["I"].hidden = True

    # --- Soru kapsamları
    narr = load_narratives("clinical")
    ws = wb.create_sheet("Soru kapsamları")
    for j, (h, w) in enumerate(zip(["Soru no", "Soru (TR)", "Question (EN)", "Alaka kapsamı"],
                                   [7, 30, 30, 100]), 1):
        c = ws.cell(row=1, column=j, value=h)
        c.font, c.alignment = bold, wrap
        ws.column_dimensions[c.column_letter].width = w
    for i, qid in enumerate(sorted(set(sample.qid)), 2):
        for j, v in enumerate([qid, q.loc[qid, "query_tr"], q.loc[qid, "query_en"],
                               narr.get(qid, "")], 1):
            c = ws.cell(row=i, column=j, value=v)
            c.font, c.alignment = font, wrap
        ws.row_dimensions[i].height = max(28, 13 * (len(narr.get(qid, "")) // 110 + 1))
    ws.freeze_panes = "B2"
    wb.save(args.vet_file)
    print(f"{Path(args.vet_file).name}: {len(sample)} satır ({len(pos)} birincil 1, {len(neg)} birincil 0); "
          f"örnek: {len(examples)}")


def cohen_kappa(a, b):
    a, b = np.asarray(a), np.asarray(b)
    po = (a == b).mean()
    pe = sum((a == c).mean() * (b == c).mean() for c in np.union1d(a, b))
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def landis_koch(k):
    """Landis ve Koch (1977) ölçeği: <0 yok, 0-0,20 önemsiz, 0,21-0,40 zayıf, 0,41-0,60 orta,
    0,61-0,80 önemli, 0,81-1 neredeyse tam."""
    for lim, name in [(0, "uyum yok"), (0.20, "önemsiz"), (0.40, "zayıf"), (0.60, "orta"),
                      (0.80, "önemli")]:
        if k <= lim:
            return name
    return "neredeyse tam"


def cmd_kappa(args):
    vet = pd.read_excel(args.vet_file, sheet_name="Etiketleme", dtype={"Soru no": str})
    vet = vet.rename(columns={"Soru no": "qid"})
    vet = vet[vet[ANS].astype(str).str.strip().str.replace(".0", "", regex=False).isin(["0", "1"])]
    qrels = pd.read_csv(EVAL / "qrels_clinical.tsv", sep="\t", dtype={"qid": str})
    m = vet.merge(qrels, on=["qid", "para_id"])
    a = m["rel"].astype(int)
    b = m[ANS].astype(float).astype(int)
    k = cohen_kappa(a, b)
    agree = (a == b).mean()
    cm = pd.crosstab(a.rename("Birincil (Claude)"), b.rename("Kontrol"))
    text = (f"# Birincil etiketler ile kontrol etiketlerinin uyumu ({Path(args.vet_file).name})\n\n"
            f"- Karşılaştırılan çift: {len(m)}\n- Ham uyum: {agree:.1%}\n"
            f"- Cohen's kappa: {k:.3f} ({landis_koch(k)} uyum; Landis ve Koch, 1977)\n\n"
            f"{cm.to_markdown()}\n")
    (EVAL / f"agreement_{Path(args.vet_file).stem}.md").write_text(text, encoding="utf-8")
    print(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "pool", "batches", "qrels", "score", "check", "kappa"])
    ap.add_argument("--set", default="clinical", choices=["clinical", "synth"])
    ap.add_argument("--depth", type=int, default=10, help="havuz derinliği")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--n", type=int, default=100, help="veteriner kontrol örneklemi")
    ap.add_argument("--vet_file", default=str(VET_FILE),
                    help="check: yazılacak, kappa: okunacak kontrol dosyası (xlsx)")
    ap.add_argument("--only", help="yalnızca bu yöntemler, ör. bm25,dense")
    ap.add_argument("--index_dir", default=str(ROOT / "indexes"))
    ap.add_argument("--paragraphs", default=str(ROOT / "data" / "processed" / "paragraphs.jsonl"))
    args = ap.parse_args()
    {"run": cmd_run, "pool": cmd_pool, "batches": cmd_batches, "qrels": cmd_qrels,
     "score": cmd_score, "check": cmd_check, "kappa": cmd_kappa}[args.cmd](args)


if __name__ == "__main__":
    main()
