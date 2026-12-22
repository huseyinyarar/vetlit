# Sonuçlar: synth (60 soru)

| Yöntem    | Dil   |   MRR@10 |   Hit@1 |   Hit@10 |
|:----------|:------|---------:|--------:|---------:|
| bm25      | TR    |    0.141 |   0.133 |    0.167 |
| bm25_mt   | TR    |    0.76  |   0.667 |    0.917 |
| dense     | TR    |    0.893 |   0.85  |    0.967 |
| hybrid    | TR    |    0.941 |   0.917 |    0.983 |
| hybrid_rr | TR    |    0.92  |   0.867 |    1     |
| bm25      | EN    |    0.927 |   0.9   |    0.983 |
| dense     | EN    |    0.944 |   0.917 |    1     |
| hybrid    | EN    |    0.945 |   0.917 |    0.983 |
| hybrid_rr | EN    |    0.957 |   0.933 |    1     |

## Eşleştirilmiş Wilcoxon testi (MRR@10, 20 karşılaştırma, Holm düzeltmesi, α=0.05)

| A              | B              |   MRR@10 A |   MRR@10 B | p       | anlamlı (Holm)   |
|:---------------|:---------------|-----------:|-----------:|:--------|:-----------------|
| bm25 (TR)      | bm25_mt (TR)   |      0.141 |      0.76  | <0.0001 | evet             |
| bm25 (TR)      | dense (TR)     |      0.141 |      0.893 | <0.0001 | evet             |
| bm25 (TR)      | hybrid (TR)    |      0.141 |      0.941 | <0.0001 | evet             |
| bm25 (TR)      | hybrid_rr (TR) |      0.141 |      0.92  | <0.0001 | evet             |
| bm25 (TR)      | bm25 (EN)      |      0.141 |      0.927 | <0.0001 | evet             |
| bm25_mt (TR)   | dense (TR)     |      0.76  |      0.893 | 0.0728  | hayır            |
| bm25_mt (TR)   | hybrid (TR)    |      0.76  |      0.941 | 0.0012  | evet             |
| bm25_mt (TR)   | hybrid_rr (TR) |      0.76  |      0.92  | 0.0088  | hayır            |
| dense (TR)     | hybrid (TR)    |      0.893 |      0.941 | 0.2937  | hayır            |
| dense (TR)     | hybrid_rr (TR) |      0.893 |      0.92  | 0.6424  | hayır            |
| dense (TR)     | dense (EN)     |      0.893 |      0.944 | 0.2974  | hayır            |
| hybrid (TR)    | hybrid_rr (TR) |      0.941 |      0.92  | 0.5427  | hayır            |
| hybrid (TR)    | hybrid (EN)    |      0.941 |      0.945 | 0.8543  | hayır            |
| hybrid_rr (TR) | hybrid_rr (EN) |      0.92  |      0.957 | 0.5041  | hayır            |
| bm25 (EN)      | dense (EN)     |      0.927 |      0.944 | 0.5178  | hayır            |
| bm25 (EN)      | hybrid (EN)    |      0.927 |      0.945 | 0.6415  | hayır            |
| bm25 (EN)      | hybrid_rr (EN) |      0.927 |      0.957 | 0.4974  | hayır            |
| dense (EN)     | hybrid (EN)    |      0.944 |      0.945 | 0.6406  | hayır            |
| dense (EN)     | hybrid_rr (EN) |      0.944 |      0.957 | 0.8064  | hayır            |
| hybrid (EN)    | hybrid_rr (EN) |      0.945 |      0.957 | 0.8127  | hayır            |
