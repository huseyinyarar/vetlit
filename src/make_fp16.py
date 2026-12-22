"""bge-m3 ve reranker'ın fp16 kopyalarını çıkarır: models/<ad>-fp16/.

Neden: Arama GPU'da zaten fp16 çalışıyor (torch_dtype=float16), ama ağırlıklar diskte
fp32 (2,27 GB). Windows'ta fp32 dosyadan yüklerken CPU'da geçici kopyalar oluşuyor;
16 GB RAM'li dizüstünde arayüz süreci ~13 GB'a çıkıp "disk belleği dosyası çok küçük"
(os error 1455) hatası verdi. fp16 dosyadan yükleme aynı ağırlıkları verir
(fp32 → fp16 dönüşümü yüklemede de aynen yapılıyordu), bellek ihtiyacı düşer.

Orijinal klasörler silinmez; build_index.py onları kullanmaya devam eder.
Kullanım: .venv/Scripts/python.exe src/make_fp16.py
"""
import gc
import shutil
import sys
from pathlib import Path

import torch
from safetensors.torch import load_file, save_file

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import FP16_MODELS  # noqa: E402

WEIGHTS = "model.safetensors"


def convert(src: Path, dst: Path):
    if (dst / WEIGHTS).exists():
        print(f"{dst.name}: zaten var, atlandı")
        return
    tmp = dst.with_name(dst.name + ".tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(src, tmp, ignore=shutil.ignore_patterns(WEIGHTS))
    sd = load_file(str(src / WEIGHTS))
    sd = {k: (v.half() if v.dtype == torch.float32 else v).contiguous() for k, v in sd.items()}
    save_file(sd, str(tmp / WEIGHTS), metadata={"format": "pt"})
    del sd
    gc.collect()
    with open(tmp / "SOURCE.txt", "a", encoding="utf-8") as f:
        f.write(f"\nfp16 kopya: src/make_fp16.py ile {src.name}/{WEIGHTS} dosyasından.\n")
    tmp.rename(dst)
    print(f"{dst.name}: {(dst / WEIGHTS).stat().st_size / 2**30:.2f} GB")


if __name__ == "__main__":
    for src, dst in FP16_MODELS:
        convert(Path(src), Path(dst))
