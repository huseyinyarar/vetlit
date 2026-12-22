"""Ortak arama arayüzü: Searcher.search(query, method, k)

Yöntemler:
    bm25       BM25, sorgu olduğu gibi (Türkçe soru İngilizce metinle eşleşemez: alt sınır)
    bm25_mt    Türkçe sorgu önce makine çevirisiyle (opus-mt-tr-en) İngilizceye çevrilir, sonra BM25
    dense      Çok dilli embedding (bge-m3) + FAISS; çeviri gerekmez
    hybrid     bm25_mt + dense, Reciprocal Rank Fusion (k=60)
    hybrid_rr  hybrid'in ilk 50 adayı, bge-reranker-v2-m3 ile yeniden sıralanır

Komut satırı:
    python src/search.py "kedilerde kronik böbrek hastalığında beslenme" --method hybrid_rr
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from config import (DENSE_MODEL, DENSE_REV, EN_TR_MODEL, MT_MODEL, MT_REV,  # noqa: E402
                    RERANK_MODEL, RERANK_REV, ROOT, gpu_model, offline)

offline()
METHODS = ["bm25", "bm25_mt", "dense", "hybrid", "hybrid_rr"]
RRF_K = 60
POOL = 50   # füzyon / yeniden sıralama aday sayısı
WIDE = 1000  # filtre ya da makale sınırı varken taranan aday sayısı

SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z(])")  # paragrafı cümlelere böl (çeviri için)
# JATS özetlerinde bölüm etiketi metne bitişik gelir ("BackgroundLameness ..."): ayır
ABS_LABEL = re.compile(r"\b(Background|Objectives?|Aims?|Introduction|Methods|Results|"
                       r"Conclusions?|Case presentation|Discussion)(?=[A-Z])")
# EN->TR çeviri modelinin bilinen terim hataları: kaynakta eşanlamlıyla değiştirilir (16 Aralık testi;
# ör. "pasturing" -> "pastırma", "foot-and-mouth disease" -> "ayak ve ağız hastalığı")
EN_SRC_FIX = [(re.compile(r"\bfoot[- ]and[- ]mouth[- ]disease\b", re.I), "FMD"),
              (re.compile(r"\bpasturing\b", re.I), "grazing")]
TR_OUT_FIX = [(re.compile(r"\bFMD\b"), "şap (FMD)")]
TR_CHARS = re.compile(r"[çğıöşüÇĞİÖŞÜ]")
TR_WORDS = re.compile(
    r"\b(ve|ile|için|bir|bu|da|de|mi|mı|nedir|nasıl|neden|hangi|olan|kedi|köpek|tedavi|"
    r"hastalık|belirti|tanı|ilaç|doz)\w*\b",
    re.IGNORECASE,
)


def is_turkish(q):
    return bool(TR_CHARS.search(q)) or len(TR_WORDS.findall(q)) >= 2


def _prep_en(sent, para):
    """Çeviri öncesi cümle: terim düzeltmeleri + cümle başındaki büyük harfin küçültülmesi.
    Model büyük harfli cümle başını özel ad gibi çevirebiliyor ("Lameness" -> "Tembellik",
    "lameness" -> "topallık"). Kelime paragrafın içinde de büyük harfle geçiyorsa (özel ad) dokunulmaz."""
    for pat, rep in EN_SRC_FIX:
        sent = pat.sub(rep, sent)
    m = re.match(r"([A-Z][a-z]+)\b", sent)
    if m:
        w = m.group(1)
        inner = [i for i in (x.start() for x in re.finditer(rf"\b{w}\b", para)) if i > 0
                 and not re.search(r"[.!?:]\s*$", para[:i])]
        if not inner:
            sent = w.lower() + sent[len(w):]
    return sent


def _cap_tr(s):
    """Türkçe cümlenin ilk harfini büyüt (i -> İ)."""
    return ({"i": "İ", "ı": "I"}.get(s[0], s[0].upper()) + s[1:]) if s else s


def rrf(rankings, k=RRF_K):
    """Reciprocal Rank Fusion: her listedeki sıraya göre 1/(k+sıra) toplanır."""
    scores = {}
    for ranking in rankings:
        for rank, idx in enumerate(ranking):
            scores[idx] = scores.get(idx, 0.0) + 1.0 / (k + rank + 1)
    return sorted(scores.items(), key=lambda x: -x[1])


class Searcher:
    def __init__(self, index_dir=ROOT / "indexes",
                 paragraphs=ROOT / "data" / "processed" / "paragraphs.jsonl"):
        self.index_dir = Path(index_dir)
        self.recs = [json.loads(l) for l in open(paragraphs, encoding="utf-8")]
        ids = json.load(open(self.index_dir / "para_ids.json"))
        assert ids == [r["para_id"] for r in self.recs], "indeks ile paragraflar uyuşmuyor"
        self._bm25 = self._faiss = self._dense = self._rerank = self._mt = self._en_tr = None
        self._mt_cache = {}
        self._tr_cache = {}
        import torch
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

    # ---------- tembel yükleme (yalnızca kullanılan model belleğe alınır) ----------
    @property
    def bm25(self):
        if self._bm25 is None:
            import bm25s
            import Stemmer
            self._stemmer = Stemmer.Stemmer("english")
            self._bm25 = bm25s.BM25.load(str(self.index_dir / "bm25"))
        return self._bm25

    @property
    def dense_model(self):
        if self._dense is None:
            import faiss
            from sentence_transformers import SentenceTransformer
            import torch
            self._faiss = faiss.read_index(str(self.index_dir / "dense.faiss"))
            gpu = self.device == "cuda"
            kw = {"torch_dtype": torch.float16} if gpu else {}
            path = gpu_model(DENSE_MODEL) if gpu else DENSE_MODEL
            self._dense = SentenceTransformer(path, device=self.device, revision=DENSE_REV,
                                              model_kwargs=kw)
            self._dense.max_seq_length = 512
        return self._dense

    @property
    def reranker(self):
        if self._rerank is None:
            from sentence_transformers import CrossEncoder
            import torch
            gpu = self.device == "cuda"
            kw = {"torch_dtype": torch.float16} if gpu else {}
            path = gpu_model(RERANK_MODEL) if gpu else RERANK_MODEL
            self._rerank = CrossEncoder(path, device=self.device, revision=RERANK_REV,
                                        max_length=512, model_kwargs=kw)
        return self._rerank

    def translate(self, q, lang=None):
        """Türkçe sorguyu İngilizceye çevirir; İngilizce sorgu aynen döner.
        lang: "tr" / "en" ile dil açıkça verilebilir; verilmezse sezgisel olarak tahmin edilir."""
        if lang == "en" or (lang is None and not is_turkish(q)):
            return q
        if q not in self._mt_cache:
            if self._mt is None:
                from transformers import MarianMTModel, MarianTokenizer
                self._mt_tok = MarianTokenizer.from_pretrained(MT_MODEL, revision=MT_REV)
                self._mt = MarianMTModel.from_pretrained(MT_MODEL, revision=MT_REV)
                self._mt = self._mt.to(self.device).eval()
            import torch
            with torch.no_grad():
                x = self._mt_tok([q], return_tensors="pt", truncation=True).to(self.device)
                y = self._mt.generate(**x, max_new_tokens=128, num_beams=4)
            self._mt_cache[q] = self._mt_tok.decode(y[0], skip_special_tokens=True)
        return self._mt_cache[q]

    def to_turkish(self, text):
        """Sonuç paragrafını Türkçeye çevirir (yalnızca arayüzde gösterim için; aramaya katılmaz).
        Uzun girdide cümle düşmesini önlemek için paragraf cümlelere bölünüp toplu çevrilir."""
        if text not in self._tr_cache:
            import torch
            if self._en_tr is None:
                from transformers import MarianMTModel, MarianTokenizer
                self._en_tr_tok = MarianTokenizer.from_pretrained(EN_TR_MODEL)
                kw = {"torch_dtype": torch.float16} if self.device == "cuda" else {}
                self._en_tr = MarianMTModel.from_pretrained(EN_TR_MODEL, **kw).to(self.device).eval()
            para = ABS_LABEL.sub(r"\1. ", text.strip())  # etiket ayrı cümle olur
            sents = [_prep_en(x, para) for x in SENT.split(para) if x]
            with torch.no_grad():
                x = self._en_tr_tok(sents, return_tensors="pt", padding=True, truncation=True,
                                    max_length=256).to(self.device)
                y = self._en_tr.generate(**x, max_new_tokens=256, num_beams=4)
            out = []
            for t in self._en_tr_tok.batch_decode(y, skip_special_tokens=True):
                for pat, rep in TR_OUT_FIX:
                    t = pat.sub(rep, t)
                out.append(_cap_tr(t))
            self._tr_cache[text] = " ".join(out)
        return self._tr_cache[text]

    def confidence(self, query, hits, lang=None):
        """Gösterilen sonuçların alaka tahmini (yeniden sıralayıcı, 0-1). Türkçe sorguda makine
        çevirisi kullanılır: etiketli havuzda alakayı daha iyi ayırır (AUC 0,84; Türkçe 0,70)."""
        if not hits:
            return []
        q = self.translate(query, lang)
        sc = self.reranker.predict([(q, f"{h['title']}\n{h['text']}") for h in hits],
                                   batch_size=16, show_progress_bar=False)
        return [float(v) for v in sc]

    # ---------- temel aramalar: (indeks, skor) listesi döner ----------
    def _bm25_search(self, q, k):
        import bm25s
        self.bm25  # indeksi ve stemmer'ı yükle
        tok = bm25s.tokenize([q], stopwords="en", stemmer=self._stemmer, show_progress=False)
        if not tok.ids[0]:
            return []
        idx, sc = self.bm25.retrieve(tok, k=min(k, len(self.recs)), show_progress=False)
        return [(int(i), float(s)) for i, s in zip(idx[0], sc[0]) if s > 0]

    def _dense_search(self, q, k):
        e = self.dense_model.encode([q], normalize_embeddings=True, convert_to_numpy=True)
        sc, idx = self._faiss.search(e.astype(np.float32), k)
        return [(int(i), float(s)) for i, s in zip(idx[0], sc[0]) if i >= 0]

    def _hybrid(self, q, k, lang=None):
        depth = max(POOL, k)
        a = [i for i, _ in self._bm25_search(self.translate(q, lang), depth)]
        b = [i for i, _ in self._dense_search(q, depth)]
        return rrf([a, b])[:k]

    def rerank(self, q, cands):
        """Aday indekslerini cross-encoder ile yeniden sırala."""
        if not cands:
            return []
        pairs = [(q, f"{self.recs[i]['title']}\n{self.recs[i]['text']}") for i in cands]
        sc = self.reranker.predict(pairs, batch_size=16, show_progress_bar=False)
        return sorted(zip(cands, map(float, sc)), key=lambda x: -x[1])

    # ---------- ortak arayüz ----------
    def search(self, query, method="hybrid_rr", k=10, filters=None, per_doc=None, lang=None):
        """Paragraf kayıtlarını skor ve sırayla döndürür.

        filters : {"species": [...], "section": [...], "year_min": int, "year_max": int}
        per_doc : makale başına en fazla kaç paragraf (None = sınırsız)
        lang    : "tr" / "en" (None = otomatik). Yalnızca çeviri adımını etkiler.
        Filtre ya da makale sınırı varsa geniş bir aday havuzundan süzülür;
        hybrid_rr'de süzme yeniden sıralamadan ÖNCE yapılır.
        """
        if method not in METHODS:
            raise ValueError(f"bilinmeyen yöntem: {method}")
        wide = bool(filters) or bool(per_doc)
        n = WIDE if wide else k

        if method == "hybrid_rr":
            cands = [i for i, _ in self._hybrid(query, WIDE if wide else POOL, lang)]
            if filters:
                cands = [i for i in cands if self._ok(self.recs[i], filters)]
            hits = self.rerank(query, cands[:POOL])
        elif method == "hybrid":
            hits = self._hybrid(query, n, lang)
        elif method == "dense":
            hits = self._dense_search(query, n)
        elif method == "bm25_mt":
            hits = self._bm25_search(self.translate(query, lang), n)
        else:  # bm25: sorgu olduğu gibi
            hits = self._bm25_search(query, n)

        out, per = [], {}
        for i, s in hits:
            r = self.recs[i]
            if filters and not self._ok(r, filters):
                continue
            if per_doc and per.get(r["doc_id"], 0) >= per_doc:
                continue
            per[r["doc_id"]] = per.get(r["doc_id"], 0) + 1
            out.append({**r, "score": s, "rank": len(out) + 1})
            if len(out) == k:
                break
        return out

    @staticmethod
    def _ok(r, f):
        if f.get("species") and not set(f["species"]) & set(r["species"]):
            return False
        if f.get("section") and r["section_canon"] not in f["section"]:
            return False
        if f.get("year_min") and (r["year"] or 0) < f["year_min"]:
            return False
        if f.get("year_max") and (r["year"] or 9999) > f["year_max"]:
            return False
        return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--method", default="hybrid_rr", choices=METHODS)
    ap.add_argument("-k", type=int, default=5)
    args = ap.parse_args()

    s = Searcher()
    if args.method in ("bm25_mt", "hybrid", "hybrid_rr") and is_turkish(args.query):
        print(f"Çeviri: {s.translate(args.query)}")
    t = time.time()
    hits = s.search(args.query, args.method, args.k)
    print(f"{args.method}: {len(hits)} sonuç, {time.time() - t:.2f} sn\n")
    for h in hits:
        au = h["authors"][0] + (" vd." if len(h["authors"]) > 1 else "") if h["authors"] else "?"
        print(f"[{h['rank']}] {h['score']:.3f} | {h['title'][:90]}")
        print(f"    {au}, {h['year']}, {h['journal']} | doi:{h['doi']} | {h['section']}")
        print(f"    {h['text'][:300]}...\n")


if __name__ == "__main__":
    main()
