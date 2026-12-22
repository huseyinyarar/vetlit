"""JATS XML makalelerini paragraf kayıtlarına çevirir.

Girdi : data/raw/xml/*.xml + data/raw/meta.jsonl (Europe PMC metadata, lisans dahil)
Çıktı : data/processed/paragraphs.jsonl  (her satır bir paragraf)

Kullanım:
    python src/parse_jats.py
"""
import argparse
import json
import random
import re
from collections import Counter
from pathlib import Path

from lxml import etree
from tqdm import tqdm

ROOT = Path(__file__).resolve().parents[1]

MIN_WORDS = 40   # daha kısa paragraflar komşusuyla birleştirilir
MAX_WORDS = 300  # ~400-450 token; daha uzunlar cümle sınırından bölünür (bge-m3 sınırı 512)

# Bilimsel içerik taşımayan kalıp bölümler
SKIP_SEC = re.compile(
    r"supplementar|funding|data availab|availability|declaration|footnote|reference|"
    r"associated data|acknowledg|abbreviation|contribution|contributor|ethic|competing|"
    r"conflict|consent|publisher|author information|author.?s.? note|generative ai",
    re.IGNORECASE,
)

# Bölüm başlığını standart IMRaD etiketine eşle (filtre ve analiz için)
SECTION_MAP = [
    ("Introduction", r"introduc|background"),
    ("Methods", r"method|material|study (design|subjects|population)|animals"),
    ("Results", r"result|finding"),
    ("Discussion", r"discuss"),
    ("Conclusion", r"conclu|recommend|summary"),
    ("Case", r"case"),
]

# Makale düzeyinde tür etiketi (başlık + özet + anahtar kelime + MeSH)
SPECIES = {
    "köpek": r"\b(dogs?|canine|canis|puppy|puppies)\b",
    "kedi": r"\b(cats?|feline|felis|kittens?)\b",
    "at": r"\b(horses?|equine|equus|foals?|mares?|stallions?|ponies|pony)\b",
    "sığır": r"\b(cattle|bovine|cows?|calf|calves|heifers?|dairy|bulls?|steers?)\b",
    "koyun/keçi": r"\b(sheep|ovine|lambs?|ewes?|goats?|caprine|small ruminants?)\b",
    "domuz": r"\b(pigs?|swine|porcine|piglets?|sows?|boars?)\b",
    "kanatlı": r"\b(poultry|chickens?|broilers?|hens?|avian|layers?|ducks?|turkeys?)\b",
    "balık": r"\b(fish|aquaculture|salmon|trout|tilapia|carp)\b",
    "egzotik/vahşi": r"\b(wildlife|rabbits?|ferrets?|rodents?|reptiles?|birds?|zoo)\b",
}
SPECIES_RE = {k: re.compile(v, re.IGNORECASE) for k, v in SPECIES.items()}

WS = re.compile(r"\s+")
EMPTY_BRACKETS = re.compile(r"\s*[\[\(]\s*[,;–\-\s]*\s*[\]\)]")
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z(])")


def text_of(el):
    """Elemanın düz metni: atıf numaraları, tablolar, şekiller ve formüller hariç."""
    if el is None:
        return ""
    el = etree.fromstring(etree.tostring(el))  # orijinali bozmamak için kopya
    for bad in el.xpath(
        ".//xref[@ref-type='bibr'] | .//table-wrap | .//fig | .//disp-formula | "
        ".//supplementary-material | .//graphic"
    ):
        tail = bad.tail
        parent = bad.getparent()
        prev = bad.getprevious()
        if tail:  # kuyruk metni korunur
            if prev is not None:
                prev.tail = (prev.tail or "") + tail
            else:
                parent.text = (parent.text or "") + tail
        parent.remove(bad)
    t = "".join(el.itertext())
    t = EMPTY_BRACKETS.sub("", t)
    t = WS.sub(" ", t).strip()
    t = re.sub(r"\s+([.,;:])", r"\1", t)
    # üst simge atıflar silinince kalan noktalama artıkları: "studies,, and" / "shown,."
    t = re.sub(r"([,;])(\s*[,;])+", r"\1", t)
    t = re.sub(r"[,;]\s*([.:])", r"\1", t)
    return t


def canon_section(title):
    t = (title or "").lower()
    for label, pat in SECTION_MAP:
        if re.search(pat, t):
            return label
    return "Other"


def article_meta(root, meta):
    am = root.find("./front/article-meta")
    m = dict(meta or {})
    if not m.get("title"):
        m["title"] = text_of(am.find("./title-group/article-title"))
    if not m.get("authors"):
        m["authors"] = [
            " ".join(filter(None, [c.findtext("name/given-names"), c.findtext("name/surname")]))
            for c in am.findall("./contrib-group/contrib[@contrib-type='author']")
        ]
    if not m.get("doi"):
        m["doi"] = am.findtext("./article-id[@pub-id-type='doi']")
    if not m.get("journal"):
        m["journal"] = root.findtext("./front/journal-meta/journal-title-group/journal-title")
    if not m.get("year"):
        y = am.findtext("./pub-date/year")
        m["year"] = int(y) if y and y.isdigit() else None
    m["article_type"] = root.get("article-type")
    return m


def iter_body(sec, top_title, sub_title):
    """sec içindeki paragrafları (bölüm, alt bölüm, metin) olarak sırayla üret."""
    for child in sec:
        if child.tag == "p":
            yield top_title, sub_title, text_of(child)
        elif child.tag == "sec":
            t = text_of(child.find("title"))
            if SKIP_SEC.search(t or ""):
                continue
            yield from iter_body(child, top_title, t or sub_title)
        elif child.tag in ("list",):
            yield top_title, sub_title, text_of(child)


def split_long(text):
    words = text.split()
    if len(words) <= MAX_WORDS:
        return [text]
    chunks, cur = [], []
    for s in SENT_SPLIT.split(text):
        if cur and len(" ".join(cur + [s]).split()) > MAX_WORDS:
            chunks.append(" ".join(cur))
            cur = []
        cur.append(s)
    if cur:
        chunks.append(" ".join(cur))
    # tek cümlesi bile çok uzunsa kelimeden böl
    out = []
    for c in chunks:
        w = c.split()
        out.extend(" ".join(w[i : i + MAX_WORDS]) for i in range(0, len(w), MAX_WORDS))
    return out


def merge_short(items):
    """Aynı bölümdeki kısa paragrafları bir sonrakiyle birleştir."""
    out = []
    for sec, sub, txt in items:
        if out and out[-1][0] == sec and len(out[-1][2].split()) < MIN_WORDS:
            out[-1] = (sec, out[-1][1], out[-1][2] + " " + txt)
        else:
            out.append((sec, sub, txt))
    return out


def parse_article(path, meta):
    root = etree.parse(str(path)).getroot()
    m = article_meta(root, meta)
    am = root.find("./front/article-meta")

    items = []
    # Özet: yapılandırılmışsa (Background/Results/...) tek paragrafta birleştirilir
    abstracts = [a for a in am.findall("abstract") if a.get("abstract-type") in (None, "abstract")]
    if abstracts:
        abs_text = text_of(abstracts[0])
        if abs_text:
            items.append(("Abstract", None, abs_text))

    body = root.find("body")
    if body is not None:
        for child in body:
            if child.tag == "p":
                items.append(("Main text", None, text_of(child)))
            elif child.tag == "sec":
                t = text_of(child.find("title")) or "Main text"
                if SKIP_SEC.search(t):
                    continue
                items.extend(iter_body(child, t, None))

    items = [(s, sub, t) for s, sub, t in items if len(t.split()) >= 5]
    items = merge_short(items)

    # Tür etiketi
    species_src = " ".join(
        [m.get("title") or "", items[0][2] if items and items[0][0] == "Abstract" else ""]
        + (m.get("keywords") or [])
        + (m.get("mesh") or [])
    )
    species = [k for k, rx in SPECIES_RE.items() if rx.search(species_src)]

    pmcid = m.get("pmcid") or path.stem
    records, n = [], 0
    for sec, sub, txt in items:
        for chunk in split_long(txt):
            records.append(
                {
                    "para_id": f"{pmcid}_p{n:03d}",
                    "doc_id": pmcid,
                    "source": "europepmc",
                    "title": m.get("title"),
                    "authors": m.get("authors") or [],
                    "year": m.get("year"),
                    "journal": m.get("journal"),
                    "doi": m.get("doi"),
                    "license": m.get("license"),
                    "article_type": m.get("article_type"),
                    "species": species,
                    "section": sec,
                    "section_canon": "Abstract" if sec == "Abstract" else canon_section(sec),
                    "subsection": sub,
                    "text": chunk,
                }
            )
            n += 1
    return records


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xml_dir", default=str(ROOT / "data" / "raw" / "xml"))
    ap.add_argument("--meta", default=str(ROOT / "data" / "raw" / "meta.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "data" / "processed" / "paragraphs.jsonl"))
    args = ap.parse_args()

    metas = {}
    if Path(args.meta).exists():
        for line in open(args.meta, encoding="utf-8"):
            m = json.loads(line)
            metas[m["pmcid"]] = m

    files = sorted(Path(args.xml_dir).glob("*.xml"))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    n_docs, n_fail, lens = 0, 0, []
    sec_c, sp_c, all_recs = Counter(), Counter(), []
    with open(args.out, "w", encoding="utf-8") as f:
        for p in tqdm(files, desc="parse"):
            try:
                recs = parse_article(p, metas.get(p.stem))
            except etree.XMLSyntaxError:
                n_fail += 1
                continue
            if not recs:
                n_fail += 1
                continue
            n_docs += 1
            sp_c.update(recs[0]["species"] or ["(etiketsiz)"])
            for r in recs:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
                lens.append(len(r["text"].split()))
                sec_c[r["section_canon"]] += 1
            all_recs.extend(random.sample(recs, 1))

    print(f"\nMakale: {n_docs}  (hatalı/boş: {n_fail})")
    print(f"Paragraf: {len(lens)}  | ort. {sum(lens)/len(lens):.0f} kelime, "
          f"min {min(lens)}, maks {max(lens)}")
    print("Bölümler:", dict(sec_c.most_common()))
    print("Türler (makale):", dict(sp_c.most_common()))
    random.seed(0)
    for r in random.sample(all_recs, 3):
        print(f"\n--- {r['para_id']} | {r['section']} | {r['title'][:80]}")
        print(r["text"][:500])


if __name__ == "__main__":
    main()
