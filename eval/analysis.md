# Ek analizler

## Klinik set: kategori bazında MRR@10

| Yöntem         |   dahiliye |   enfeksiyon |   farmakoloji |   ortopedi |   solunum |
|:---------------|-----------:|-------------:|--------------:|-----------:|----------:|
| bm25 (TR)      |      0.133 |        0     |         0.25  |      0     |     0     |
| bm25_mt (TR)   |      0.503 |        0.8   |         0.629 |      0.15  |     0.45  |
| dense (TR)     |      0.533 |        0.8   |         0.867 |      0.265 |     0.6   |
| hybrid (TR)    |      0.7   |        0.8   |         0.8   |      0.54  |     0.8   |
| hybrid_rr (TR) |      0.511 |        0.567 |         0.8   |      0.494 |     0.55  |
| bm25 (EN)      |      0.7   |        0.617 |         0.656 |      0.767 |     0.62  |
| dense (EN)     |      0.525 |        1     |         1     |      0.629 |     0.767 |
| hybrid (EN)    |      0.57  |        1     |         0.75  |      0.9   |     0.7   |
| hybrid_rr (EN) |      0.683 |        1     |         1     |      1     |     0.722 |

## Havuz

- Çift: 1247; alakalı: 364 (%29.2)
- Soru başına çift: ort. 41.6 (en az 24, en çok 61)
- Soru başına alakalı: ort. 12.1 (en az 0, en çok 27)
- Alakalısı olmayan soru: C02, C04

## Alakalı paragraf katkısı (ilk 10)

| Çalıştırma     |   Bulduğu alakalı |   Yalnızca onun bulduğu |
|:---------------|------------------:|------------------------:|
| bm25 (TR)      |                13 |                       1 |
| bm25_mt (TR)   |                92 |                      12 |
| dense (TR)     |               109 |                      16 |
| hybrid (TR)    |               109 |                       4 |
| hybrid_rr (TR) |               116 |                      15 |
| bm25 (EN)      |               134 |                      19 |
| dense (EN)     |               145 |                      17 |
| hybrid (EN)    |               157 |                       8 |
| hybrid_rr (EN) |               173 |                      22 |

## Aynı sorunun TR ve EN sonuçlarının örtüşmesi

| Set      | Yöntem                   |   TR-EN Jaccard (ilk 10) |
|:---------|:-------------------------|-------------------------:|
| synth    | bm25                     |                    0.045 |
| synth    | dense                    |                    0.342 |
| synth    | hybrid                   |                    0.364 |
| synth    | hybrid_rr                |                    0.306 |
| synth    | bm25_mt (TR) ~ bm25 (EN) |                    0.313 |
| clinical | bm25                     |                    0.065 |
| clinical | dense                    |                    0.256 |
| clinical | hybrid                   |                    0.296 |
| clinical | hybrid_rr                |                    0.288 |
| clinical | bm25_mt (TR) ~ bm25 (EN) |                    0.416 |

## Sorgu süreleri (synth, sn)

| method    | lang   |   n |   mean_s |   p95_s |   max_s |
|:----------|:-------|----:|---------:|--------:|--------:|
| bm25      | tr     |  60 |   0.0017 |  0.003  |  0.0035 |
| bm25_mt   | tr     |  60 |   0.1203 |  0.1783 |  0.2048 |
| dense     | tr     |  60 |   0.0526 |  0.0584 |  0.0821 |
| hybrid    | tr     |  60 |   0.1958 |  0.2615 |  0.2952 |
| hybrid_rr | tr     |  60 |   1.1731 |  1.3282 |  1.4451 |
| bm25      | en     |  60 |   0.0015 |  0.0043 |  0.0053 |
| dense     | en     |  60 |   0.0519 |  0.0594 |  0.0627 |
| hybrid    | en     |  60 |   0.0547 |  0.0614 |  0.0738 |
| hybrid_rr | en     |  60 |   1.0659 |  1.233  |  1.3074 |

## Sorgu süreleri (clinical, sn)

| method    | lang   |   n |   mean_s |   p95_s |   max_s |
|:----------|:-------|----:|---------:|--------:|--------:|
| bm25      | tr     |  30 |   0.0016 |  0.0028 |  0.0034 |
| bm25_mt   | tr     |  30 |   0.0935 |  0.1298 |  0.1464 |
| dense     | tr     |  30 |   0.0547 |  0.064  |  0.0799 |
| hybrid    | tr     |  30 |   0.168  |  0.2096 |  0.2176 |
| hybrid_rr | tr     |  30 |   1.1272 |  1.2186 |  1.2383 |
| bm25      | en     |  30 |   0.0009 |  0.0033 |  0.0057 |
| dense     | en     |  30 |   0.0511 |  0.0582 |  0.059  |
| hybrid    | en     |  30 |   0.0539 |  0.0652 |  0.0844 |
| hybrid_rr | en     |  30 |   1.0245 |  1.1207 |  1.1775 |
