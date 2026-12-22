"""Rapor için ek analizler (evaluate.py score'dan sonra çalıştırılır).

  python src/analyze.py            # eval/analysis.md

1. Klinik set: kategori (dahiliye, ortopedi, ...) bazında MRR@10 ve P@5
2. Havuz istatistikleri: çift sayısı, alakalı sayısı, alakalısı olmayan soru
3. Her çalıştırmanın havuza tek başına kattığı alakalı paragraflar
4. Aynı yöntemde TR ve EN sorguların ilk 10 sonucunun örtüşmesi (Jaccard): yöntem dilden ne
   kadar bağımsız?
5. Sorgu süreleri (eval/runs/latency_*.csv)
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from evaluate import EVAL, RUNS, load_queries, per_query_scores, run_file  # noqa: E402


def top10(qset, method, lang):
    f = run_file(qset, method, lang)
    if not f.exists():
        return None
    d = pd.read_csv(f, sep="\t", dtype={"qid": str})
    return d[d["rank"] <= 10].groupby("qid")["para_id"].apply(set).to_dict()


def main():
    out = ["# Ek analizler\n"]

    # 1) kategori
    scores = per_query_scores("clinical") if (EVAL / "qrels_clinical.tsv").exists() else {}
    if scores:
        cat = load_queries("clinical").set_index("qid")["category"]
        rows = []
        for (m, l), df in scores.items():
            g = df.join(cat).groupby("category")[["MRR@10", "P@5"]].mean()
            for c, r in g.iterrows():
                rows.append({"Yöntem": f"{m} ({l.upper()})", "Kategori": c,
                             "MRR@10": round(r["MRR@10"], 3), "P@5": round(r["P@5"], 3)})
        t = pd.DataFrame(rows).pivot(index="Yöntem", columns="Kategori", values="MRR@10")
        t = t.reindex([f"{m} ({l.upper()})" for m, l in RUNS])
        out += ["## Klinik set: kategori bazında MRR@10\n", t.round(3).to_markdown(), ""]

        # 2) havuz
        qrels = pd.read_csv(EVAL / "qrels_clinical.tsv", sep="\t", dtype={"qid": str})
        per_q = qrels.groupby("qid")["rel"].agg(["size", "sum"])
        out += ["## Havuz\n",
                f"- Çift: {len(qrels)}; alakalı: {int(qrels.rel.sum())} "
                f"(%{100 * qrels.rel.mean():.1f})",
                f"- Soru başına çift: ort. {per_q['size'].mean():.1f} "
                f"(en az {per_q['size'].min()}, en çok {per_q['size'].max()})",
                f"- Soru başına alakalı: ort. {per_q['sum'].mean():.1f} "
                f"(en az {per_q['sum'].min()}, en çok {per_q['sum'].max()})",
                f"- Alakalısı olmayan soru: {', '.join(per_q.index[per_q['sum'] == 0]) or 'yok'}", ""]

        # 3) tek başına katkı
        rel = {(r.qid, r.para_id) for r in qrels.itertuples() if r.rel > 0}
        found = {}
        for m, l in RUNS:
            t10 = top10("clinical", m, l) or {}
            found[(m, l)] = {(q, p) for q, ps in t10.items() for p in ps} & rel
        rows = []
        for k, s in found.items():
            others = set().union(*[v for kk, v in found.items() if kk != k])
            rows.append({"Çalıştırma": f"{k[0]} ({k[1].upper()})", "Bulduğu alakalı": len(s),
                         "Yalnızca onun bulduğu": len(s - others)})
        out += ["## Alakalı paragraf katkısı (ilk 10)\n",
                pd.DataFrame(rows).to_markdown(index=False), ""]

    # 4) TR-EN örtüşmesi
    rows = []
    for qset in ("synth", "clinical"):
        for m in ["bm25", "dense", "hybrid", "hybrid_rr"]:
            a, b = top10(qset, m, "tr"), top10(qset, m, "en")
            if a is None or b is None:
                continue
            qids = load_queries(qset)["qid"]
            j = [len(a.get(q, set()) & b.get(q, set())) / max(1, len(a.get(q, set()) | b.get(q, set())))
                 for q in qids]
            rows.append({"Set": qset, "Yöntem": m, "TR-EN Jaccard (ilk 10)": round(sum(j) / len(j), 3)})
        a, b = top10(qset, "bm25_mt", "tr"), top10(qset, "bm25", "en")
        if a is not None and b is not None:
            qids = load_queries(qset)["qid"]
            j = [len(a.get(q, set()) & b.get(q, set())) / max(1, len(a.get(q, set()) | b.get(q, set())))
                 for q in qids]
            rows.append({"Set": qset, "Yöntem": "bm25_mt (TR) ~ bm25 (EN)",
                         "TR-EN Jaccard (ilk 10)": round(sum(j) / len(j), 3)})
    if rows:
        out += ["## Aynı sorunun TR ve EN sonuçlarının örtüşmesi\n",
                pd.DataFrame(rows).to_markdown(index=False), ""]

    # 5) süre
    for qset in ("synth", "clinical"):
        f = EVAL / "runs" / f"latency_{qset}.csv"
        if f.exists():
            out += [f"## Sorgu süreleri ({qset}, sn)\n", pd.read_csv(f).to_markdown(index=False), ""]

    (EVAL / "analysis.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
