"""Modelleri Hugging Face'ten proje içindeki models/ klasörüne indirir.

- Yalnızca gereken dosyalar iner (ONNX, pickle .bin, görseller vb. atlanır).
- Büyük dosyalar 4 paralel parça hâlinde, HTTP Range ile indirilir.
- Bağlantı 30 sn yanıt vermezse o parça kaldığı yerden yeniden başlar; yarım parçalar korunur.
- Her model klasörüne kaynağını (depo + dal + commit) yazan SOURCE.txt bırakılır.

Kullanım:
    python src/download_models.py
"""
import sys
import threading
import time
from pathlib import Path
from urllib.parse import quote

import requests

sys.path.insert(0, str(Path(__file__).parent))
from config import MODEL_DIR, MODELS  # noqa: E402

PARTS = 4
BIG = 50_000_000  # bu boyutun üstündeki dosyalar parçalı indirilir
CHUNK = 1 << 20
session = requests.Session()
# Sıkıştırma istenmez: sunucu 1 KB üstü JSON dosyalarını gzip ile gönderince Content-Length
# başlığı gelmiyor ve boyut doğrulanamıyor.
session.headers["Accept-Encoding"] = "identity"


def url(repo, rev, path):
    return f"https://huggingface.co/{repo}/resolve/{quote(rev, safe='')}/{path}"


def head(u):
    for attempt in range(20):
        try:
            r = session.head(u, allow_redirects=True, timeout=30)
            r.raise_for_status()
            commit = r.history[0].headers.get("X-Repo-Commit") if r.history else r.headers.get("X-Repo-Commit")
            return int(r.headers["Content-Length"]), commit
        except (requests.RequestException, KeyError):
            time.sleep(min(30, 2 + attempt * 3))
    raise RuntimeError(f"HEAD başarısız: {u}")


def fetch_range(u, part_file, start, end, progress, key):
    """[start, end] baytlarını part_file'a, kaldığı yerden devam ederek indir."""
    want = end - start + 1
    while True:
        have = part_file.stat().st_size if part_file.exists() else 0
        progress[key] = have
        if have >= want:
            return
        try:
            with session.get(u, headers={"Range": f"bytes={start + have}-{end}"},
                             stream=True, timeout=(15, 30)) as r:
                if r.status_code != 206:
                    raise requests.RequestException(f"HTTP {r.status_code}")
                with open(part_file, "ab") as f:
                    for chunk in r.iter_content(CHUNK):
                        f.write(chunk)
                        have += len(chunk)
                        progress[key] = have
        except requests.RequestException:
            time.sleep(3)  # takılma / kopma: kaldığı yerden yeniden dene


def download(repo, rev, path, dest):
    u = url(repo, rev, path)
    size, commit = head(u)
    if dest.exists() and dest.stat().st_size == size:
        return commit
    dest.parent.mkdir(parents=True, exist_ok=True)
    n = PARTS if size > BIG else 1
    bounds = [(i * size // n, (i + 1) * size // n - 1) for i in range(n)]
    parts = [dest.with_name(dest.name + f".part{i}") for i in range(n)]
    progress = {}
    threads = [threading.Thread(target=fetch_range, args=(u, p, a, b, progress, i), daemon=True)
               for i, (p, (a, b)) in enumerate(zip(parts, bounds))]
    for t in threads:
        t.start()
    t0, last = time.time(), 0
    while any(t.is_alive() for t in threads):
        time.sleep(15 if n > 1 else 1)
        done = sum(progress.values())
        if n > 1:
            speed = (done - last) / 15 / 1e6
            print(f"  {path}: {done / 1e9:.2f}/{size / 1e9:.2f} GB  ({speed:.1f} MB/sn)", flush=True)
        last = done
    with open(dest, "wb") as out:
        for p in parts:
            out.write(p.read_bytes())
    assert dest.stat().st_size == size, f"boyut tutmuyor: {dest}"
    for p in parts:
        p.unlink()
    if n > 1:
        print(f"  {path}: tamam ({(time.time() - t0) / 60:.1f} dk)", flush=True)
    return commit


def main():
    for name, repo, rev, files in MODELS:
        target = MODEL_DIR / name
        print(f"[{repo} @ {rev}] -> {target}", flush=True)
        commit = None
        for f in files:
            commit = download(repo, rev, f, target / f) or commit
        (target / "SOURCE.txt").write_text(
            f"repo: {repo}\nrevision: {rev}\ncommit: {commit}\nfiles: {', '.join(files)}\n",
            encoding="utf-8")
        print(f"[{repo}] hazır", flush=True)
    print("TÜM MODELLER HAZIR", flush=True)


if __name__ == "__main__":
    main()
