# Alaka Etiketleme Kılavuzu

Her (soru, paragraf) çifti için tek bir soru sorulur:

> **Bu paragraf, soruyu soran veteriner hekime soruyla doğrudan ilgili ve kullanılabilir bilgi veriyor mu?**

## 1 = Alakalı

- Paragraf sorunun **konusunu** (hastalık, durum, tanı, tedavi, risk faktörü, ilaç vb.) ele alıyor **ve**
- soruda bir **hayvan türü** belirtilmişse paragraf o türle ilgili (ya da o türü de kapsayan bir karşılaştırma/derleme) **ve**
- soruya kısmen de olsa doğrudan katkı sağlayan bir bilgi içeriyor: bulgu, oran, öneri, tanı ölçütü, mekanizma, yöntem karşılaştırması.

## 0 = Alakasız

- Yalnızca kelime ortaklığı var, konu farklı (ör. soru köpekte pankreatit, paragraf pankreas tümörü).
- Konu doğru ama **tür yanlış** (ör. soru kedilerde astım, paragraf yalnızca atlarda astım).
- Konu doğru ama paragraf soruya bilgi katmayan yöntemsel ayrıntı içeriyor (örnek toplama, istatistik yazılımı, etik onay, cihaz ayarları).
- Makalenin başlığı alakalı, ama **paragrafın kendisi** soruyla ilgili bilgi içermiyor.

## Kurallar

- Paragraf metni değerlendirilir; makale başlığı yalnızca bağlam (tür, konu) için kullanılır.
- Etiketleyici, paragrafı hangi yöntemin hangi sırada getirdiğini bilmez (kör değerlendirme).
- Kararsız kalınan durumda soru: *"Bu paragrafı okuyan hekim sorusu hakkında yeni ve doğru bir şey öğrenir mi?"* Evetse 1.

## Süreç

1. **Havuzlama (pooling):** Her soru için 9 çalıştırmanın (5 yöntem × TR, 4 yöntem × EN) ilk 10 sonucu birleştirilir → `eval/pool_clinical.csv`.
2. **Birincil etiketleyici:** büyük dil modeli (Claude Opus 5.5, Anthropic), bu kılavuzla, tek geçişte → `eval/qrels_clinical.tsv`.
3. **İnsan kontrolü:** bir veteriner hekim, rastgele seçilen 100 çifti (birincil etiketlerin 50'si 1, 50'si 0; etiketler gizli) aynı kılavuzla etiketler → `eval/vet_check.xlsx`.
4. **Uyum:** Cohen's kappa ve ham uyum → `eval/agreement.md`. Yorum (Landis & Koch, 1977): 0,61–0,80 önemli, 0,81–1,00 neredeyse tam uyum.
