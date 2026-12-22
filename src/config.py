"""Ortak ayarlar: modeller ve yolları.

Modeller src/download_models.py ile proje içindeki models/ klasörüne indirilir ve oradan
yüklenir (ağ bağlantısı gerekmez, sürümler sabit kalır).

Not: bge-m3 ve opus-mt-tr-en ana dalda yalnızca pickle (.bin) ağırlık sunuyor; transformers
bunları torch < 2.6 ile yüklemiyor (CVE-2025-32434). Bu yüzden Hugging Face'in resmi dönüştürme
botunun (SFconvertbot) açtığı PR dallarındaki safetensors kopyaları kullanılır.
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "models"

# (klasör adı, Hugging Face deposu, dal, indirilecek dosyalar)
MODELS = [
    ("bge-m3", "BAAI/bge-m3", "refs/pr/130", [
        "config.json", "config_sentence_transformers.json", "modules.json",
        "sentence_bert_config.json", "1_Pooling/config.json", "sentencepiece.bpe.model",
        "special_tokens_map.json", "tokenizer.json", "tokenizer_config.json",
        "model.safetensors"]),
    ("opus-mt-tr-en", "Helsinki-NLP/opus-mt-tr-en", "refs/pr/1", [
        "config.json", "generation_config.json", "source.spm", "target.spm",
        "tokenizer_config.json", "vocab.json", "model.safetensors"]),
    ("bge-reranker-v2-m3", "BAAI/bge-reranker-v2-m3", "main", [
        "config.json", "sentencepiece.bpe.model", "special_tokens_map.json",
        "tokenizer.json", "tokenizer_config.json", "model.safetensors"]),
    # Yalnızca arayüzde sonuç paragraflarını Türkçeye çevirmek için (aramaya ve ölçümlere katılmaz).
    # PR 10: lm_head düzeltmesinden (PR 4) sonraki ana dalın safetensors kopyası.
    ("opus-mt-tc-big-en-tr", "Helsinki-NLP/opus-mt-tc-big-en-tr", "refs/pr/10", [
        "config.json", "generation_config.json", "source.spm", "target.spm",
        "special_tokens_map.json", "tokenizer_config.json", "vocab.json", "model.safetensors"]),
]

DENSE_MODEL = str(MODEL_DIR / "bge-m3")
MT_MODEL = str(MODEL_DIR / "opus-mt-tr-en")
RERANK_MODEL = str(MODEL_DIR / "bge-reranker-v2-m3")
EN_TR_MODEL = str(MODEL_DIR / "opus-mt-tc-big-en-tr")

# GPU'da arama için fp16 kopyalar (src/make_fp16.py üretir). Ağırlıklar aynı; yalnızca
# yükleme belleği düşer (16 Aralık: fp32 dosyadan yükleme os error 1455 verdi).
FP16_MODELS = [(DENSE_MODEL, DENSE_MODEL + "-fp16"), (RERANK_MODEL, RERANK_MODEL + "-fp16")]


def gpu_model(path):
    """fp16 kopyası varsa onu, yoksa orijinali döndürür."""
    fp16 = path + "-fp16"
    return fp16 if os.path.exists(os.path.join(fp16, "model.safetensors")) else path

# Arayüzdeki "doğrudan cevap bulunamamış olabilir" uyarısı: gösterilen sonuçların en yüksek
# yeniden sıralayıcı puanı (Türkçe sorguda makine çevirisiyle) bu eşiğin altındaysa uyarı verilir.
# Seçim: src/calibrate_confidence.py (16 Aralık 2026). Arayüz varsayılanının ilk 5 sonucunda
# klinik sette alakalısı olmayan 9 durumun 7'sini yakalar; yanlış alarm klinik sette 4/51,
# otomatik sette 3/120. Eşik klinik sette seçildiği için iyimser olabilir.
CONF_THRESHOLD = 0.65
# Yerel klasörden yüklendiği için dal/sürüm parametresi gerekmez
DENSE_REV = MT_REV = RERANK_REV = None


def offline():
    """Hugging Face'e hiç bağlanma; her şey models/ klasöründen yüklenir.
    huggingface_hub içe aktarılmadan önce çağrılmalı."""
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
