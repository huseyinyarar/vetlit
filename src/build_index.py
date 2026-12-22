"""paragraphs.jsonl'dan BM25 ve dense (bge-m3 + FAISS) indekslerini kurar.

Çıktılar (indexes/):
    para_ids.json          paragrafların indeks sırası
    bm25/                  bm25s indeksi (İngilizce kök bulma + stopword)
    emb/part_XXXX.npy      embedding parçaları (kesilirse kaldığı yerden devam)
    dense.faiss            normalize vektörler, IndexFlatIP (= kosinüs benzerliği)

Kullanım:
    python src/build_index.py                 # ikisi birden
    python src/build_index.py --only bm25
    python src/build_index.py --only dense --batch 16
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from config import DENSE_MODEL, DENSE_REV, ROOT, offline  # noqa: E402

offline()
PART = 4096  # parça başına paragraf


def doc_text(r):
    """İndekslenen metin: makale başlığı bağlam olarak paragrafın önüne eklenir."""
    return f"{r['title']}\n{r['text']}"


def load(paragraphs):
    recs = [json.loads(l) for l in open(paragraphs, encoding="utf-8")]
    return recs


def build_bm25(recs, out):
    import bm25s
    import Stemmer

    stemmer = Stemmer.Stemmer("english")
    t = time.time()
    tokens = bm25s.tokenize([doc_text(r) for r in recs], stopwords="en", stemmer=stemmer,
                            show_progress=False)
    retriever = bm25s.BM25()
    retriever.index(tokens, show_progress=False)
    retriever.save(str(out / "bm25"))
    print(f"BM25 hazır: {len(recs)} paragraf, {time.time() - t:.0f} sn")


def build_dense(recs, out, batch):
    import faiss
    import torch
    from sentence_transformers import SentenceTransformer

    emb_dir = out / "emb"
    emb_dir.mkdir(parents=True, exist_ok=True)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    # GPU'da ağırlıklar doğrudan fp16 yüklenir (4 GB VRAM'de fp32 yükleme tepesini önler)
    kw = {"torch_dtype": torch.float16} if device == "cuda" else {}
    model = SentenceTransformer(DENSE_MODEL, device=device, revision=DENSE_REV, model_kwargs=kw)
    model.max_seq_length = 512
    print(f"Dense model: {DENSE_MODEL} ({device}, {next(model.parameters()).dtype})", flush=True)

    texts = [doc_text(r) for r in recs]
    n_parts = (len(texts) + PART - 1) // PART
    t = time.time()
    for i in range(n_parts):
        f = emb_dir / f"part_{i:04d}.npy"
        if f.exists():
            continue
        chunk = texts[i * PART : (i + 1) * PART]
        e = model.encode(
            chunk, batch_size=batch, normalize_embeddings=True,
            convert_to_numpy=True, show_progress_bar=False,
        ).astype(np.float32)
        np.save(f, e)
        done = (i + 1) * PART
        print(f"  parça {i + 1}/{n_parts}  ({min(done, len(texts))} paragraf, "
              f"{time.time() - t:.0f} sn)", flush=True)

    embs = np.concatenate([np.load(emb_dir / f"part_{i:04d}.npy") for i in range(n_parts)])
    assert len(embs) == len(recs), "embedding sayısı paragraf sayısıyla uyuşmuyor; emb/ klasörünü sil"
    index = faiss.IndexFlatIP(embs.shape[1])
    index.add(embs)
    faiss.write_index(index, str(out / "dense.faiss"))
    print(f"FAISS hazır: {index.ntotal} vektör × {embs.shape[1]} boyut")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paragraphs", default=str(ROOT / "data" / "processed" / "paragraphs.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "indexes"))
    ap.add_argument("--only", choices=["bm25", "dense"])
    ap.add_argument("--batch", type=int, default=32)
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    recs = load(args.paragraphs)
    ids = [r["para_id"] for r in recs]
    ids_file = out / "para_ids.json"
    if ids_file.exists() and json.load(open(ids_file)) != ids:
        raise SystemExit("paragraphs.jsonl değişmiş: indexes/ klasörünü silip yeniden kur.")
    json.dump(ids, open(ids_file, "w"))

    if args.only in (None, "bm25"):
        build_bm25(recs, out)
    if args.only in (None, "dense"):
        build_dense(recs, out, args.batch)


if __name__ == "__main__":
    main()
