"""Makale düzeyinde kanıt türü etiketi ve geri çekilme işareti (yalnızca arayüz için).

Kaynak sırası:
1. Europe PMC metadata'sındaki yayın türleri (data/raw/meta.jsonl, `pub_types`): MEDLINE yayın
   türleri (NLM dizinleyicileri atar; ör. "Systematic Review", "Randomized Controlled Trial,
   Veterinary", "Case Reports") ve JATS article-type ("review-article", "case-report").
2. Bunlar tasarımı söylemiyorsa başlık ve özetteki tasarım ifadeleri ("retrospective study",
   "cross-sectional" vb.).

Etiket otomatik çıkarılır ve hatalı olabilir; aramaya ve ölçümlere katılmaz.
"""
import json
import re
from collections import defaultdict

# (sıra, kod, etiket) — sıra küçüldükçe kanıt hiyerarşisinde yukarıdadır
LEVELS = {
    "sr": (1, "Sistematik derleme / meta-analiz"),
    "rct": (2, "Randomize kontrollü çalışma"),
    "trial": (3, "Klinik deneme"),
    "obs": (4, "Gözlemsel çalışma"),
    "primary": (5, "Araştırma makalesi"),
    "case": (6, "Vaka sunumu"),
    "review": (7, "Derleme / görüş"),
}

PT = {
    "sr": {"Systematic Review", "Meta-Analysis", "systematic-review"},
    "rct": {"Randomized Controlled Trial", "Randomized Controlled Trial, Veterinary"},
    "trial": {"Controlled Clinical Trial", "Clinical Trial", "Clinical Trial, Veterinary"},
    "obs": {"Observational Study", "Observational Study, Veterinary"},
    "case": {"Case Reports", "case-report"},
    "review": {"Review", "review-article", "Scoping Review", "Consensus Statement", "discussion"},
}
TITLE = {
    "sr": re.compile(r"systematic review|meta-?analy", re.I),
    # Tekil "trial/study" şartı: "quality of randomised controlled trials" gibi başlıklar RKÇ değildir
    "rct": re.compile(r"\brandomi[sz]ed\b[^.:]*?\b(trial|study)\b(?!s)|\bRCT\b", re.I),
    "trial": re.compile(r"(clinical|controlled|field) trial\b(?!s)", re.I),
    "case": re.compile(r"case report|case series|\ba case of\b", re.I),
    "review": re.compile(r"\breview\b|consensus statement", re.I),
}
# Gözlemsel tasarım: başlıkta ya da özette açıkça söylenmiş olmalı
OBS = re.compile(r"retrospective (cohort |case[- ]control |observational )?(study|analysis|review of)|"
                 r"prospective (cohort|observational)|cohort study|case[- ]control (study|design)|"
                 r"cross[- ]sectional (study|survey|design|analysis)|observational study|"
                 r"longitudinal (cohort |observational )?study", re.I)
SCOPING = re.compile(r"scoping review", re.I)
RETRACTED = {"Retracted Publication"}


def classify(pub_types, title, abstract=""):
    """-> (kod, geri_çekilmiş_mi)."""
    pts = set(pub_types or [])
    retracted = bool(pts & RETRACTED) or title.upper().startswith("RETRACTED")
    if SCOPING.search(title) or "Scoping Review" in pts:
        return "review", retracted
    for code in ("sr", "rct", "trial", "case"):
        if pts & PT[code] or TITLE[code].search(title):
            return code, retracted
    if pts & PT["obs"] or OBS.search(title) or OBS.search(abstract):
        return "obs", retracted
    if pts & PT["review"] or TITLE["review"].search(title):
        return "review", retracted
    return "primary", retracted


def load(meta_path, recs):
    """{doc_id: {"code", "rank", "label", "retracted"}} — recs: paragraf kayıtları (özet için)."""
    abstracts = defaultdict(list)
    for r in recs:
        if r.get("section_canon") == "Abstract":
            abstracts[r["doc_id"]].append(r["text"])
    out = {}
    with open(meta_path, encoding="utf-8") as f:
        for line in f:
            m = json.loads(line)
            code, retracted = classify(m.get("pub_types"), m.get("title") or "",
                                       " ".join(abstracts.get(m["pmcid"], [])))
            rank, label = LEVELS[code]
            out[m["pmcid"]] = {"code": code, "rank": rank, "label": label, "retracted": retracted}
    return out
