# Sonuçlar: clinical (30 soru)

| Yöntem    | Dil   |   MRR@10 |   P@5 |   nDCG@10 |
|:----------|:------|---------:|------:|----------:|
| bm25      | TR    |    0.086 | 0.047 |     0.048 |
| bm25_mt   | TR    |    0.506 | 0.36  |     0.384 |
| dense     | TR    |    0.6   | 0.427 |     0.43  |
| hybrid    | TR    |    0.723 | 0.46  |     0.486 |
| hybrid_rr | TR    |    0.572 | 0.433 |     0.457 |
| bm25      | EN    |    0.676 | 0.507 |     0.539 |
| dense     | EN    |    0.741 | 0.567 |     0.564 |
| hybrid    | EN    |    0.748 | 0.567 |     0.622 |
| hybrid_rr | EN    |    0.848 | 0.667 |     0.723 |

## Eşleştirilmiş Wilcoxon testi (MRR@10, 20 karşılaştırma, Holm düzeltmesi, α=0.05)

| A              | B              |   MRR@10 A |   MRR@10 B | p       | anlamlı (Holm)   |
|:---------------|:---------------|-----------:|-----------:|:--------|:-----------------|
| bm25 (TR)      | bm25_mt (TR)   |      0.086 |      0.506 | <0.0001 | evet             |
| bm25 (TR)      | dense (TR)     |      0.086 |      0.6   | <0.0001 | evet             |
| bm25 (TR)      | hybrid (TR)    |      0.086 |      0.723 | <0.0001 | evet             |
| bm25 (TR)      | hybrid_rr (TR) |      0.086 |      0.572 | <0.0001 | evet             |
| bm25 (TR)      | bm25 (EN)      |      0.086 |      0.676 | <0.0001 | evet             |
| bm25_mt (TR)   | dense (TR)     |      0.506 |      0.6   | 0.3715  | hayır            |
| bm25_mt (TR)   | hybrid (TR)    |      0.506 |      0.723 | 0.0123  | hayır            |
| bm25_mt (TR)   | hybrid_rr (TR) |      0.506 |      0.572 | 0.9090  | hayır            |
| dense (TR)     | hybrid (TR)    |      0.6   |      0.723 | 0.0940  | hayır            |
| dense (TR)     | hybrid_rr (TR) |      0.6   |      0.572 | 0.9497  | hayır            |
| dense (TR)     | dense (EN)     |      0.6   |      0.741 | 0.0973  | hayır            |
| hybrid (TR)    | hybrid_rr (TR) |      0.723 |      0.572 | 0.0621  | hayır            |
| hybrid (TR)    | hybrid (EN)    |      0.723 |      0.748 | 0.7920  | hayır            |
| hybrid_rr (TR) | hybrid_rr (EN) |      0.572 |      0.848 | 0.0006  | evet             |
| bm25 (EN)      | dense (EN)     |      0.676 |      0.741 | 0.4301  | hayır            |
| bm25 (EN)      | hybrid (EN)    |      0.676 |      0.748 | 0.1272  | hayır            |
| bm25 (EN)      | hybrid_rr (EN) |      0.676 |      0.848 | 0.0338  | hayır            |
| dense (EN)     | hybrid (EN)    |      0.741 |      0.748 | 0.9915  | hayır            |
| dense (EN)     | hybrid_rr (EN) |      0.741 |      0.848 | 0.2150  | hayır            |
| hybrid (EN)    | hybrid_rr (EN) |      0.748 |      0.848 | 0.1442  | hayır            |
