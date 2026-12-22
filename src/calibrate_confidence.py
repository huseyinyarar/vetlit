"""Arayüzdeki "doğrudan cevap bulunamadı" uyarısı için güven puanı ve eşiğin seçimi.

Aday puanlar (gösterilen her sonuç için hesaplanabilir, ucuz):
    rr     : bge-reranker-v2-m3 puanı, sorgunun kendisiyle (0-1)
    rr_mt  : aynı, Türkçe sorgunun makine çevirisiyle (İngilizce sorguda rr ile aynı)
    cos    : bge-m3 kosinüs benzerliği
1) Çift düzeyi: klinik setin etiketli 1.247 (soru, paragraf) çiftinde her puanın alakayı ayırma
   gücü (ROC AUC), Türkçe ve İngilizce sorgu için ayrı ayrı.
2) Soru düzeyi: arayüzün varsayılan ayarındaki ilk 5 sonuç (TR -> hybrid, EN -> hybrid_rr) için
   "en yüksek puan < eşik" kuralı. Klinik sette ilk 5'te alakalısı olmayan sorular yakalanmalı;
   otomatik sette (her sorunun cevabı külliyatta var) yanlış alarm az olmalı.

Çıktı: eval/confidence_pairs.csv, eval/confidence_queries.csv, ekrana özet.
    python src/calibrate_confidence.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

sys.path.insert(0, str(Path(__file__).parent))
from search import Searcher  # noqa: E402

EVAL = Path(__file__).resolve().parents[1] / "eval"
TOP = 5


def main():
    s = Searcher()
    pid2i = {r["para_id"]: i for i, r in enumerate(s.recs)}
    s.dense_model  # FAISS indeksini de yükler

    def doc_text(i):
        return f"{s.recs[i]['title']}\n{s.recs[i]['text']}"

    def scores(q, idx):
        """Verilen paragraflar için (rr, cos)."""
        rr = s.reranker.predict([(q, doc_text(i)) for i in idx], batch_size=16,
                                show_progress_bar=False)
        e = s.dense_model.encode([q], normalize_embeddings=True, convert_to_numpy=True)[0]
        cos = np.array([float(s._faiss.reconstruct(int(i)) @ e) for i in idx])
        return np.asarray(rr, dtype=float), cos

    # ---------------- 1) çift düzeyi (klinik)
    q = pd.read_csv(EVAL / "translations_clinical.tsv", sep="\t", dtype=str).set_index("qid")
    qrels = pd.read_csv(EVAL / "qrels_clinical.tsv", sep="\t", dtype={"qid": str})
    rows = []
    for qid, g in qrels.groupby("qid"):
        idx = [pid2i[p] for p in g.para_id]
        rr_tr, cos_tr = scores(q.loc[qid, "query_tr"], idx)
        rr_mt, _ = scores(q.loc[qid, "query_mt"], idx)
        rr_en, cos_en = scores(q.loc[qid, "query_en"], idx)
        rows.append(g.assign(rr_tr=rr_tr, rr_mt=rr_mt, cos_tr=cos_tr, rr_en=rr_en, cos_en=cos_en))
    pairs = pd.concat(rows)
    pairs.to_csv(EVAL / "confidence_pairs.csv", index=False)
    y = (pairs.rel > 0).astype(int)
    print(f"Çift düzeyi ROC AUC ({len(pairs)} çift, {y.sum()} alakalı):")
    for c in ["rr_tr", "rr_mt", "cos_tr", "rr_en", "cos_en"]:
        print(f"  {c:7s} {roc_auc_score(y, pairs[c]):.3f}")

    # ---------------- 2) soru düzeyi (arayüz varsayılanı: TR hybrid, EN hybrid_rr)
    out = []
    for qset in ["clinical", "synth"]:
        qq = pd.read_csv(EVAL / f"translations_{qset}.tsv", sep="\t", dtype=str).set_index("qid")
        src = qq["doc_id"].to_dict() if qset == "synth" else None  # sorunun kaynak makalesi
        for lang, method in [("tr", "hybrid"), ("en", "hybrid_rr")]:
            run = pd.read_csv(EVAL / "runs" / f"{qset}_{method}_{lang}.tsv", sep="\t",
                              dtype={"qid": str})
            run = run[run["rank"] <= TOP]
            for qid, g in run.groupby("qid"):
                idx = [pid2i[p] for p in g.para_id]
                rr, cos = scores(qq.loc[qid, f"query_{lang}"], idx)
                rr_mt = scores(qq.loc[qid, "query_mt"], idx)[0] if lang == "tr" else rr
                if qset == "clinical":
                    rel = set(qrels[(qrels.qid == qid) & (qrels.rel > 0)].para_id)
                    answered = bool(rel & set(g.para_id))
                else:
                    answered = bool(src and src.get(qid) in set(g.doc_id))
                out.append({"set": qset, "lang": lang, "qid": qid, "answered@5": answered,
                            "max_rr": rr.max(), "max_rr_mt": rr_mt.max(), "max_cos": cos.max()})
    qd = pd.DataFrame(out)
    qd.to_csv(EVAL / "confidence_queries.csv", index=False)

    print("\nSoru düzeyi: ilk 5'te alakalı sonuç olmayan sorular")
    print(qd[~qd["answered@5"]].round(3).to_string(index=False))
    print("\nEşik taraması (uyarı = en yüksek puan < eşik):")
    for col in ["max_rr", "max_rr_mt", "max_cos"]:
        print(f"\n  {col}")
        for t in np.round(np.arange(0.05, 0.95, 0.05), 2) if col != "max_cos" else \
                np.round(np.arange(0.40, 0.75, 0.025), 3):
            flag = qd[col] < t
            c = qd[qd.set == "clinical"]
            cf = flag[qd.set == "clinical"]
            sf = flag[qd.set == "synth"]
            print(f"    {t:.3f}: klinik cevapsız yakalanan {int((cf & ~c['answered@5']).sum())}/"
                  f"{int((~c['answered@5']).sum())}, klinik cevaplı yanlış alarm "
                  f"{int((cf & c['answered@5']).sum())}/{int(c['answered@5'].sum())}, "
                  f"otomatik set yanlış alarm {int(sf.sum())}/{int(sf.size)}")


if __name__ == "__main__":
    main()
