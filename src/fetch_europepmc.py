"""Europe PMC'den açık erişimli veteriner makalelerini indirir.

1) Arama API'si ile makale listesini (metadata) çeker -> data/raw/meta.jsonl
2) Her makalenin JATS XML tam metnini indirir      -> data/raw/xml/{PMCID}.xml
   (önce NCBI PMC'nin AWS açık veri kopyasından, olmazsa Europe PMC'den)

Kaldığı yerden devam eder: meta.jsonl'da olan ve XML'i inmiş makaleler atlanır.

Kullanım:
    python src/fetch_europepmc.py --max 200
    python src/fetch_europepmc.py --max 3000
"""
import argparse
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
from tqdm import tqdm

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"
S3 = "https://pmc-oa-opendata.s3.amazonaws.com"

# 2297-1769 = Frontiers in Veterinary Science, 1746-6148 = BMC Veterinary Research
DEFAULT_QUERY = (
    "(ISSN:2297-1769 OR ISSN:1746-6148) AND OPEN_ACCESS:Y AND HAS_FT:Y "
    "AND (LICENSE:\"cc by\" OR LICENSE:\"cc0\")"
)

# Bilimsel içerik taşımayan kayıtlar (geri çekme, düzeltme vb.)
SKIP_TITLE = re.compile(
    r"^(retraction|correction|erratum|corrigendum|expression of concern|editorial:)",
    re.IGNORECASE,
)
SKIP_PUBTYPE = {"retraction of publication", "published erratum", "editorial"}

session = requests.Session()
session.headers["User-Agent"] = "vet-literature-search/0.1 (academic course project)"


def get(url, params=None, retries=4):
    for attempt in range(retries):
        try:
            r = session.get(url, params=params, timeout=60)
            if r.status_code == 200:
                return r
            if r.status_code == 404:
                return None
        except requests.RequestException:
            pass
        time.sleep(2 ** attempt)
    return None


def slim(rec):
    """API kaydından ihtiyacımız olan alanları al."""
    authors = [
        a.get("fullName") for a in rec.get("authorList", {}).get("author", []) if a.get("fullName")
    ]
    journal = rec.get("journalInfo", {}).get("journal", {}).get("title")
    pubtypes = rec.get("pubTypeList", {}).get("pubType", [])
    return {
        "pmcid": rec.get("pmcid"),
        "pmid": rec.get("pmid"),
        "doi": rec.get("doi"),
        "title": rec.get("title"),
        "authors": authors,
        "year": int(rec["pubYear"]) if rec.get("pubYear", "").isdigit() else None,
        "journal": journal,
        "license": rec.get("license"),
        "pub_types": pubtypes,
        "keywords": rec.get("keywordList", {}).get("keyword", []),
        "mesh": [
            m.get("descriptorName")
            for m in rec.get("meshHeadingList", {}).get("meshHeading", [])
            if m.get("descriptorName")
        ],
    }


def keep(meta):
    if not meta["pmcid"] or not meta["title"]:
        return False
    if SKIP_TITLE.match(meta["title"].strip()):
        return False
    if any(p.lower() in SKIP_PUBTYPE for p in meta["pub_types"]):
        return False
    return True


def search(query, max_n, meta_path, sort="P_PDATE_D desc"):
    """cursorMark ile sayfalayarak metadata topla; mevcut kayıtları koru."""
    seen = {}
    if meta_path.exists():
        for line in meta_path.open(encoding="utf-8"):
            m = json.loads(line)
            seen[m["pmcid"]] = m
    if len(seen) >= max_n:
        return list(seen.values())[:max_n]

    cursor = "*"
    page_size = min(1000, max(100, max_n))
    with meta_path.open("a", encoding="utf-8") as f, tqdm(
        total=max_n, initial=len(seen), desc="metadata"
    ) as bar:
        while len(seen) < max_n:
            r = get(
                f"{BASE}/search",
                params={
                    "query": query,
                    "format": "json",
                    "resultType": "core",
                    "pageSize": page_size,
                    "cursorMark": cursor,
                    "sort": sort,
                },
            )
            if r is None:
                raise RuntimeError("Arama isteği başarısız oldu.")
            data = r.json()
            results = data.get("resultList", {}).get("result", [])
            if not results:
                break
            for rec in results:
                m = slim(rec)
                if keep(m) and m["pmcid"] not in seen:
                    seen[m["pmcid"]] = m
                    f.write(json.dumps(m, ensure_ascii=False) + "\n")
                    bar.update(1)
                    if len(seen) >= max_n:
                        break
            nxt = data.get("nextCursorMark")
            if not nxt or nxt == cursor:
                break
            cursor = nxt
            time.sleep(0.3)
    return list(seen.values())[:max_n]


def s3_xml(pmcid):
    """PMC açık erişim kopyası (NCBI, AWS Open Data): PMCxxx.{sürüm}/PMCxxx.{sürüm}.xml.
    Europe PMC'nin fullTextXML servisinden ~10 kat hızlı. En son sürümü alır."""
    r = get(f"{S3}/", params={"list-type": "2", "prefix": f"{pmcid}.", "delimiter": "/"})
    if r is None:
        return None
    versions = re.findall(rf"<Prefix>({pmcid}\.(\d+))/</Prefix>", r.text)
    if not versions:
        return None
    folder = max(versions, key=lambda v: int(v[1]))[0]
    return get(f"{S3}/{folder}/{folder}.xml")


def download_xml(pmcid, xml_dir, pause):
    out = xml_dir / f"{pmcid}.xml"
    if out.exists() and out.stat().st_size > 0:
        return "var"
    r = s3_xml(pmcid)
    if r is None:  # yedek: Europe PMC
        r = get(f"{BASE}/{pmcid}/fullTextXML")
    time.sleep(pause)
    if r is None or not r.content.strip().startswith(b"<"):
        return "yok"
    out.write_bytes(r.content)
    return "indi"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", default=DEFAULT_QUERY)
    ap.add_argument("--max", type=int, default=200)
    ap.add_argument("--sort", default="P_PDATE_D desc", help="ör. \"CITED desc\" (en çok atıf alan)")
    ap.add_argument("--out", default=str(ROOT / "data" / "raw"))
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--pause", type=float, default=0.1, help="istekler arası bekleme (sn)")
    args = ap.parse_args()

    out = Path(args.out)
    xml_dir = out / "xml"
    xml_dir.mkdir(parents=True, exist_ok=True)

    metas = search(args.query, args.max, out / "meta.jsonl", args.sort)
    print(f"Metadata: {len(metas)} makale")

    stats = {"var": 0, "indi": 0, "yok": 0}
    with ThreadPoolExecutor(args.workers) as ex:
        futs = [ex.submit(download_xml, m["pmcid"], xml_dir, args.pause) for m in metas]
        for fu in tqdm(as_completed(futs), total=len(futs), desc="xml"):
            stats[fu.result()] += 1
    print(f"XML: {stats['indi']} yeni, {stats['var']} zaten vardı, {stats['yok']} bulunamadı")


if __name__ == "__main__":
    main()
