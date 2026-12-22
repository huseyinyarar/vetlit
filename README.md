# VetLit: Veterinerlik Alanında Anlamsal Literatür Arama

Doğal Dil İşleme dersi dönem projesi (2026), Afyon Kocatepe Üniversitesi Bilgisayar Mühendisliği.
Proje yürütücüsü: Hüseyin YARAR · Danışman: Dr. Öğretim Üyesi Özkan ASLAN

Veteriner hekim Türkçe ya da İngilizce bir soru yazar; sistem açık erişimli veteriner
makalelerinden en alakalı paragrafları kaynak bilgisiyle (başlık, yazarlar, yıl, dergi, DOI)
getirir. Sistem cevap **üretmez**, kaynağı gösterir.

Projenin bilimsel kısmı, beş arama yönteminin Türkçe ve İngilizce sorgularla karşılaştırılmasıdır.
Ayrıntılar sonuç raporundadır (`report/rapor_taslak.md`, şekiller `report/figures/`).

![Arama ekranı](report/figures/sekil_3.png)

## Yöntemler

| Kod | Yöntem |
|---|---|
| `bm25` | BM25 anahtar kelime araması, sorgu olduğu gibi (başlangıç yöntemi) |
| `bm25_mt` | Türkçe soru makine çevirisiyle (opus-mt-tr-en) İngilizceye çevrilir, sonra BM25 |
| `dense` | Çok dilli embedding (BAAI/bge-m3) + FAISS; çeviri gerekmez |
| `hybrid` | `bm25_mt` + `dense`, Reciprocal Rank Fusion (k=60) |
| `hybrid_rr` | `hybrid`'in ilk 50 adayı, BAAI/bge-reranker-v2-m3 ile yeniden sıralanır |

Arayüz varsayılan olarak sorgunun diline göre seçer: Türkçe → `hybrid`, İngilizce → `hybrid_rr`.

## Arayüz

Streamlit arayüzü (`app.py`) dört sekmeden oluşur:

- **Arama:** her sonuç kartında künye, kanıt düzeyi, hayvan türü ve makale bölümü etiketleri,
  sorguya en yakın cümlenin vurgusu, alaka tahmini, DOI ve Europe PMC bağlantıları ile isteğe bağlı
  Türkçe çeviri bulunur. Türkçe soruda BM25 için kullanılan makine çevirisi de gösterilir.
  En yüksek alaka tahmini eşiğin (%65) altında kalırsa "doğrudan cevap bulunamamış olabilir"
  uyarısı çıkar.
- **Yöntem karşılaştırma:** aynı soru için beş yöntemin ilk sonuçları yan yana; birden çok
  yöntemin bulduğu makaleler işaretlenir.
- **Değerlendirme:** iki soru setinde yöntem × sorgu dili MRR@10 grafikleri.
- **Hakkında:** sistem mimarisi, veri ve sınırlılıklar.

Kenar çubuğunda yöntem, sonuç sayısı, çeviri ve sıralama seçenekleri ile hayvan türü, makale
bölümü ve yayın yılı filtreleri yer alır. Tema ve sunucu ayarları `.streamlit/config.toml`
dosyasındadır; sunucu yalnızca bu bilgisayardan (127.0.0.1) erişilecek şekilde açılır.

## Sonuçlar (klinik soru testi, 30 soru, MRR@10)

| Yöntem | Türkçe sorgu | İngilizce sorgu |
|---|---:|---:|
| bm25 | 0,086 | 0,676 |
| bm25_mt | 0,506 | – |
| dense | 0,600 | 0,741 |
| hybrid | **0,723** | 0,748 |
| hybrid_rr | 0,572 | **0,848** |

Tüm tablolar ve anlamlılık testleri: `eval/results_clinical.md`, `eval/results_synth.md`,
`eval/analysis.md`.

## Gereksinimler

- Python 3.11, ~16 GB RAM, ~15 GB boş disk (veri, indeksler, modeller).
- NVIDIA GPU önerilir (geliştirme: RTX 3050, 4 GB, fp16). GPU yoksa sistem CPU'da da çalışır,
  ancak indeks üretimi saatler, yeniden sıralama birkaç saniye sürer.
- Paket sürümleri `requirements.txt` içinde sabitlenmiştir (gerekçe dosyanın başında).

## Kurulum (Windows)

```bash
python -m venv .venv
# NVIDIA GPU varsa:
.venv/Scripts/python -m pip install torch==2.5.1 --index-url https://download.pytorch.org/whl/cu121
# GPU yoksa:  .venv/Scripts/python -m pip install torch==2.5.1 --index-url https://download.pytorch.org/whl/cpu
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python src/download_models.py   # ~5,4 GB, models/ klasörüne
.venv/Scripts/python src/make_fp16.py         # isteğe bağlı: GPU'da bellek kullanımını azaltan fp16 kopyalar
```

Linux/macOS'ta `.venv/Scripts/` yerine `.venv/bin/` kullanın.

## Veri

Veri, indeksler ve modeller boyut ve lisans nedeniyle depoda **yer almaz**; aşağıdaki betiklerle
yeniden üretilir.

- Kaynak: Europe PMC REST API. *Frontiers in Veterinary Science* (ISSN 2297-1769) ve
  *BMC Veterinary Research* (ISSN 1746-6148) dergilerinin açık erişimli, tam metinli,
  yalnızca **CC BY / CC0** lisanslı makaleleri. Her paragraf kaydı makalenin lisansını taşır.
- Külliyat: 3.000 makale (en yeni 200 + en çok atıf alan 2.800) → 107.472 paragraf.
  Atıf sayıları zamanla değiştiği için yeniden indirilen küme birkaç makale farklı olabilir;
  projede kullanılan makalelerin listesi `eval/corpus_pmcids.tsv` dosyasındadır.
- Tam metinler JATS XML olarak NCBI PMC'nin AWS Open Data kopyasından (`pmc-oa-opendata`),
  olmazsa Europe PMC `fullTextXML` servisinden indirilir.
- Telifli kaynaklar (ders kitapları, MSD Veterinary Manual) veri olarak kullanılmamıştır.

## Çalıştırma

```bash
# 1) Veri
.venv/Scripts/python src/fetch_europepmc.py --max 200
.venv/Scripts/python src/fetch_europepmc.py --max 3000 --sort "CITED desc"
.venv/Scripts/python src/parse_jats.py

# 2) İndeksler: BM25 + bge-m3/FAISS (RTX 3050'de ~35 dk)
.venv/Scripts/python src/build_index.py

# 3) Komut satırından arama
.venv/Scripts/python src/search.py "kedilerde kronik böbrek hastalığında beslenme" --method hybrid

# 4) Arayüz (http://127.0.0.1:8501)
.venv/Scripts/streamlit run app.py --server.address 127.0.0.1
```

## Değerlendirme

```bash
.venv/Scripts/python src/evaluate.py run   --set synth
.venv/Scripts/python src/evaluate.py score --set synth
.venv/Scripts/python src/evaluate.py run   --set clinical
.venv/Scripts/python src/evaluate.py pool  --set clinical   # 9 koşulun ilk 10 sonucu
.venv/Scripts/python src/evaluate.py batches                # eval/label/Cxx.txt (kör, karıştırılmış)
#   etiketler eval/label/judgments.tsv dosyasındadır: qid <TAB> alakalı numaralar
.venv/Scripts/python src/evaluate.py qrels                  # -> eval/qrels_clinical.tsv
.venv/Scripts/python src/evaluate.py score --set clinical
.venv/Scripts/python src/evaluate.py kappa --vet_file eval/ai_check.xlsx   # ikinci etiketleyiciyle uyum
.venv/Scripts/python src/analyze.py                         # eval/analysis.md
.venv/Scripts/python src/calibrate_confidence.py            # "cevap bulunamadı" uyarısının eşiği
.venv/Scripts/python report/make_figures.py                 # rapor şekilleri
```

- **Klinik soru testi** (`eval/queries_clinical.tsv`): 30 soru, TR + EN. Alaka paragraf düzeyinde,
  havuzlama (pooling) ile etiketlendi: 1.247 çift (`eval/qrels_clinical.tsv`).
  Metrikler: P@5, MRR@10, nDCG@10.
- **Makale bulma testi** (`eval/queries_synth.tsv`): 60 soru; her biri rastgele seçilmiş bir makalenin
  özetinden yazıldı. O makaleden paragraf gelirse isabet. Metrikler: MRR@10, Hit@1, Hit@10.
- Anlamlılık: soru başına skorlarla eşleştirilmiş Wilcoxon testi, Holm düzeltmesi.

## Üretken yapay zekâ kullanımı

Kod, test soruları, alaka etiketleri ve rapor taslağı Anthropic'in Claude modelleriyle
hazırlanmıştır (Claude Code ortamında Claude Opus 5.5). Birincil alaka etiketleri Claude Opus 5.5,
100 çiftlik kontrol örneklemi Claude Sonnet 5.5 tarafından bağımsız olarak verilmiştir
(`eval/agreement_ai_check.md`). Planlanan veteriner hekim kontrolü yapılamamıştır.
Ayrıntılar raporun 2.6. bölümündedir.

## Klasörler

```
src/config.py                model adları, yolları, güven eşiği
src/download_models.py       modelleri models/ klasörüne indirir
src/make_fp16.py             GPU için fp16 model kopyaları
src/fetch_europepmc.py       metadata + JATS XML indirme
src/parse_jats.py            XML → data/processed/paragraphs.jsonl
src/build_index.py           BM25 + FAISS indeksleri
src/search.py                ortak arama arayüzü: Searcher.search(query, method, k)
src/evidence.py              kanıt düzeyi etiketi (MEDLINE yayın türü + başlık kuralları)
src/evaluate.py              çalıştırma, havuzlama, metrikler, anlamlılık, kappa
src/analyze.py               ek analizler
src/calibrate_confidence.py  "doğrudan cevap bulunamamış olabilir" eşiğinin seçimi
app.py                       Streamlit arayüzü
eval/                        soru setleri, etiketler, çalıştırmalar, sonuç tabloları
report/                      sonuç raporu kaynağı, şekiller, Word çıktısı üreten betik
```

## Lisans ve atıf

Külliyattaki metinler, kaynak makalelerin CC BY / CC0 lisanslarıyla kullanılmıştır; `eval/`
altındaki etiketleme dosyalarında yer alan paragraf alıntıları da bu lisanslara tabidir ve her
biri makale kimliğiyle (PMCID) kaynağına bağlanır. Kullanılan modeller: BAAI/bge-m3 (MIT),
BAAI/bge-reranker-v2-m3 (Apache 2.0), Helsinki-NLP/opus-mt-tr-en ve opus-mt-tc-big-en-tr
(CC BY 4.0).
