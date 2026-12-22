<div align="center">

# 🐾 VetLit

### Veteriner literatüründe Türkçe–İngilizce anlamsal arama

Veteriner hekim Türkçe ya da İngilizce bir soru yazar; VetLit açık erişimli İngilizce makalelerden
en alakalı paragrafları **kaynağıyla birlikte** getirir. Cevap üretmez, kaynağı gösterir.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Aray%C3%BCz-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![FAISS](https://img.shields.io/badge/Vekt%C3%B6r%20arama-FAISS-0467DF)
![Veri](https://img.shields.io/badge/Veri-Europe%20PMC%20%C2%B7%20CC%20BY-2E7D32)

**3.000 makale · 107.472 paragraf · 5 arama yöntemi · 90 test sorusu**

Doğal Dil İşleme dersi dönem projesi · Afyon Kocatepe Üniversitesi Bilgisayar Mühendisliği · 2026<br>
Proje yürütücüsü: **Hüseyin YARAR** · Danışman: **Dr. Öğretim Üyesi Özkan ASLAN**

</div>

![VetLit arama ekranı](report/figures/sekil_3.png)

<p align="center"><sub>Türkçe bir soru: sistem hibrit aramayı kendisi seçti. Sarı vurgu soruya en yakın cümle, yeşil etiket kanıt düzeyi,
alttaki kutu paragrafın Türkçe makine çevirisi.</sub></p>

## Projede neler yapıldı?

- **Veri:** Europe PMC'den 3.000 açık erişimli veteriner makalesi (yalnızca CC BY / CC0 lisanslı) indirildi ve
  107.472 paragrafa ayrıldı. Her paragraf makalenin künyesi ve lisansıyla birlikte saklanıyor.
- **Beş arama yöntemi:** anahtar kelime araması (BM25), çeviri + BM25, çok dilli embedding (bge-m3),
  hibrit füzyon ve yeniden sıralama aynı sistemde çalışıyor.
- **Ölçüm:** 90 test sorusu her yöntemde hem Türkçe hem İngilizce soruldu, 1.247 soru–paragraf çifti
  etiketlendi ve farklar istatistiksel testlerle sınandı.
- **Arayüz:** Streamlit'te arama, yöntem karşılaştırma, değerlendirme ve hakkında sekmeleri; sonuçların Türkçe
  çevirisi, kanıt düzeyi etiketi ve "cevap bulunamamış olabilir" uyarısı.
- **Rapor:** sonuç raporunun kaynağı ve şekilleri [`report/`](report/) klasöründe.

## Nasıl çalışır?

![Sistem mimarisi](report/figures/sekil_1.png)

Türkçe soru iki yoldan aranır: makine çevirisiyle İngilizceye çevrilip anahtar kelime indeksinde, çeviri
yapılmadan çok dilli modelle anlam (vektör) indeksinde. İki sonuç listesi birleştirilir. İngilizce sorularda
en üstteki 50 aday ayrıca soruyu ve paragrafı birlikte okuyan bir modelle yeniden sıralanır.

| Yöntem | Kod | Nasıl çalışır? |
|---|---|---|
| BM25 (çevirisiz) | `bm25` | Sorudaki kelimeleri paragraflarda arar (başlangıç yöntemi) |
| Çeviri + BM25 | `bm25_mt` | Türkçe soru opus-mt-tr-en ile İngilizceye çevrilir, sonra BM25 |
| Çok dilli embedding | `dense` | bge-m3 anlam vektörleri + FAISS; çeviri gerekmez |
| Hibrit füzyon | `hybrid` | Çeviri + BM25 ile embedding sonuçlarını sıraya göre birleştirir (RRF) |
| Hibrit + yeniden sıralama | `hybrid_rr` | Hibrit listenin ilk 50 adayını bge-reranker-v2-m3 yeniden puanlar |

Arayüz yöntemi sorunun diline göre kendisi seçer: Türkçe soruda hibrit füzyon, İngilizce soruda hibrit + yeniden sıralama.

## Sonuçlar

MRR@10: doğru sonuç ilk sıradaysa 1, ikinci sıradaysa 1/2 puan… En iyi değer 1.

| Yöntem | Makale bulma testi<br>Türkçe | Makale bulma testi<br>İngilizce | Klinik soru testi<br>Türkçe | Klinik soru testi<br>İngilizce |
|---|---:|---:|---:|---:|
| BM25 (çevirisiz) | 0,141 | 0,927 | 0,086 | 0,676 |
| Çeviri + BM25 | 0,760 | – | 0,506 | – |
| Çok dilli embedding | 0,893 | 0,944 | 0,600 | 0,741 |
| Hibrit füzyon | **0,941** | 0,945 | **0,723** | 0,748 |
| Hibrit + yeniden sıralama | 0,920 | **0,957** | 0,572 | **0,848** |

![Yöntem ve soru diline göre sonuçlar](report/figures/sekil_2.png)

- **Çeviri yapılmazsa** Türkçe soruyla İngilizce makale bulunamıyor (BM25: 0,141 ve 0,086).
- **Hibrit füzyon** Türkçe sorularda İngilizce sorular kadar başarılı (0,941'e karşı 0,945; 0,723'e karşı 0,748).
- **Genel amaçlı çeviri modeli** veteriner terimlerinde sık hata yapıyor: 30 klinik sorunun 13'ünde
  ("topallık" → *clumsy*, "şap" → *smack disease*).
- **Yeniden sıralama** İngilizcede en iyi sonucu veriyor, Türkçede başarıyı düşürüyor.

Bütün tablolar ve anlamlılık testleri: [`eval/results_clinical.md`](eval/results_clinical.md),
[`eval/results_synth.md`](eval/results_synth.md), [`eval/analysis.md`](eval/analysis.md).

## Arayüzden görüntüler

![VetLit kısa tanıtım](docs/vetlit_demo.gif)

<p align="center"><sub>Türkçe soruda sistem hibrit füzyonu seçer ve soruyu BM25 için İngilizceye çevirir; İngilizce soruda
hibrit + yeniden sıralamaya geçer.</sub></p>

<table>
<tr>
<td width="50%"><img src="report/figures/sekil_4.png" alt="Yöntem karşılaştırma ekranı"></td>
<td width="50%"><img src="report/figures/sekil_5.png" alt="Cevap bulunamadı uyarısı"></td>
</tr>
<tr>
<td><sub><b>Yöntem karşılaştırma:</b> beş yöntemin aynı soruya verdiği ilk sonuçlar yan yana; birden çok yöntemin bulduğu makaleler işaretlenir.</sub></td>
<td><sub><b>Uyarı:</b> sonuçların hiçbiri soruya yeterince yakın değilse (alaka tahmini %65'in altında) kullanıcı uyarılır.</sub></td>
</tr>
</table>

![Değerlendirme sekmesi](docs/ekran_degerlendirme.png)

<p align="center"><sub><b>Değerlendirme sekmesi:</b> iki testin sonuçları arayüzün içinde de görülebilir.</sub></p>

<details>
<summary><b>Soru bazında sonuçlar (ısı haritası)</b></summary>

![Klinik soru testinde soru başına MRR@10](report/figures/sekil_7.png)

Koyu renk, alakalı paragrafın ilk sıralarda geldiğini; en açık renk, ilk 10 sonuçta hiç alakalı paragraf olmadığını gösterir.
</details>

## Kurulum ve çalıştırma

Gereksinimler: Python 3.11, ~16 GB RAM, ~15 GB boş disk. NVIDIA GPU önerilir (geliştirme: RTX 3050, 4 GB);
GPU yoksa CPU'da da çalışır, ancak indeks üretimi uzun sürer. Paket sürümleri `requirements.txt` içinde sabittir.

```bash
# 1) Ortam (Windows; Linux/macOS'ta .venv/Scripts yerine .venv/bin)
python -m venv .venv
.venv/Scripts/python -m pip install torch==2.5.1 --index-url https://download.pytorch.org/whl/cu121   # GPU yoksa: .../whl/cpu
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python src/download_models.py   # modeller, ~5,4 GB
.venv/Scripts/python src/make_fp16.py         # isteğe bağlı: GPU için fp16 kopyalar

# 2) Veri ve indeksler
.venv/Scripts/python src/fetch_europepmc.py --max 200
.venv/Scripts/python src/fetch_europepmc.py --max 3000 --sort "CITED desc"
.venv/Scripts/python src/parse_jats.py
.venv/Scripts/python src/build_index.py       # RTX 3050'de ~35 dk

# 3) Arama
.venv/Scripts/python src/search.py "kedilerde kronik böbrek hastalığında beslenme" --method hybrid
.venv/Scripts/streamlit run app.py            # http://127.0.0.1:8501
```

<details>
<summary><b>Değerlendirmeyi yeniden çalıştırma</b></summary>

```bash
.venv/Scripts/python src/evaluate.py run   --set synth
.venv/Scripts/python src/evaluate.py score --set synth
.venv/Scripts/python src/evaluate.py run   --set clinical
.venv/Scripts/python src/evaluate.py pool  --set clinical   # 9 çalıştırmanın ilk 10 sonucu
.venv/Scripts/python src/evaluate.py batches                # eval/label/Cxx.txt (kör, karıştırılmış)
.venv/Scripts/python src/evaluate.py qrels                  # eval/label/judgments.tsv -> eval/qrels_clinical.tsv
.venv/Scripts/python src/evaluate.py score --set clinical
.venv/Scripts/python src/evaluate.py kappa --vet_file eval/ai_check.xlsx   # ikinci etiketleyiciyle uyum
.venv/Scripts/python src/analyze.py                         # eval/analysis.md
.venv/Scripts/python src/calibrate_confidence.py            # uyarı eşiği
.venv/Scripts/python report/make_figures.py                 # rapor şekilleri
```

- **Klinik soru testi** (`eval/queries_clinical.tsv`): 30 soru, Türkçe + İngilizce. Alaka paragraf düzeyinde
  etiketlendi (1.247 çift, `eval/qrels_clinical.tsv`). Ölçütler: MRR@10, P@5, nDCG@10.
- **Makale bulma testi** (`eval/queries_synth.tsv`): 60 soru; her biri rastgele seçilen bir makalenin özetinden
  yazıldı, o makaleden paragraf gelirse isabet. Ölçütler: MRR@10, Hit@1, Hit@10.
- Anlamlılık: eşleştirilmiş Wilcoxon testi, Holm düzeltmesi.
</details>

## Veri

Veri, indeksler ve modeller boyut ve lisans nedeniyle depoda **yer almaz**; yukarıdaki betiklerle yeniden üretilir.

- **Kaynak:** Europe PMC REST API. *Frontiers in Veterinary Science* ve *BMC Veterinary Research* dergilerinin
  açık erişimli, tam metinli, **CC BY / CC0** lisanslı makaleleri (en yeni 200 + en çok atıf alan 2.800).
  Kullanılan makalelerin listesi: [`eval/corpus_pmcids.tsv`](eval/corpus_pmcids.tsv).
- Tam metinler JATS XML olarak NCBI PMC'nin AWS açık veri kopyasından, olmazsa Europe PMC'den indirilir.
- Telifli kaynaklar (ders kitapları, MSD Veterinary Manual) veri olarak kullanılmamıştır.

## Üretken yapay zekâ kullanımı ve sınırlılıklar

Projede üretken yapay zekâ araçları (Anthropic Claude) kodlama, test sorularının ve alaka etiketlerinin
hazırlanması ve rapor yazımında kullanıldı; iş bölümü raporun 2.5. bölümündedir. Alaka etiketleri bir büyük
dil modeliyle verildi ve 100 çiftlik örneklemde ikinci bir modelle kontrol edildi (uyum %95, kappa 0,90).
Planlanan veteriner hekim kontrolü yapılamadı; sınırlılıklar raporun 3.3. bölümünde.

<details>
<summary><b>Klasör yapısı</b></summary>

```
src/config.py                model adları, yolları, uyarı eşiği
src/download_models.py       modelleri models/ klasörüne indirir
src/make_fp16.py             GPU için fp16 model kopyaları
src/fetch_europepmc.py       künye bilgileri + JATS XML indirme
src/parse_jats.py            XML → data/processed/paragraphs.jsonl
src/build_index.py           BM25 + FAISS indeksleri
src/search.py                ortak arama arayüzü: Searcher.search(query, method, k)
src/evidence.py              kanıt düzeyi etiketi
src/evaluate.py              çalıştırma, havuzlama, ölçütler, anlamlılık, kappa
src/analyze.py               ek analizler
src/calibrate_confidence.py  "cevap bulunamamış olabilir" eşiğinin seçimi
app.py                       Streamlit arayüzü
eval/                        soru setleri, etiketler, çalıştırmalar, sonuç tabloları
report/                      sonuç raporunun kaynağı, şekiller, Word çıktısı üreten betik
docs/                        README'deki arayüz görüntüleri
```
</details>

## Lisans ve atıf

Külliyattaki metinler kaynak makalelerin CC BY / CC0 lisanslarıyla kullanılmıştır; `eval/` altındaki paragraf
alıntıları da bu lisanslara tabidir ve her biri makale kimliğiyle (PMCID) kaynağına bağlanır. Kullanılan modeller:
BAAI/bge-m3 (MIT), BAAI/bge-reranker-v2-m3 (Apache 2.0), Helsinki-NLP/opus-mt-tr-en ve opus-mt-tc-big-en-tr (CC BY 4.0).
