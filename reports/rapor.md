# Video Oyunu Satışları — Analiz Raporu

> Bu dosya `python -m vgsales run` ile otomatik üretilir; elle düzenlemeyin.

## 1. Veri

- 16.598 oyun, 31 platform, 578 yayıncı, 12 tür; toplam 8.916 milyon kopya.
- Yılı eksik 271 kayıt zaman analizlerinden çıkarıldı; 2016 yarım kazındığı ve 2017+ yalnızca birkaç kayıt içerdiği için (348 kayıt) zaman serileri 2015'te biter.
- Eleştirmen puanı 8.042, kullanıcı puanı 7.491, ESRB 9.826 oyunda mevcut.

## 2. Pazar

- Satış zirvesi 2008 (678 M kopya); en çok oyun 2009'da çıktı (1.431).
- Oyun başına ortalama satış 1985–1994'te 2,15 M, 2006–2015'te 0,51 M.
- Japonya'nın payı 1990'larda %29, 2010–2015'te %12.
- Gini = 0,715; en çok satan %1 → satışın %21'i, %10 → %59'i. Hit (1 M+) oyunlar: oyunların %12,5'i, satışın %64'i.

## 3. Hipotez testleri (Holm düzeltmeli)

| # | Hipotez | Test | Etki | p (Holm) | Sonuç |
|---|---|---|---|---|---|
| H1 | Oyunların Japonya'dan aldığı satış payı türe göre farklıdır | Kruskal–Wallis H | ε² = 0,11 | < 0,001 | **Desteklendi** |
| H2 | Rol yapma oyunlarının Japonya payı diğer türlerden yüksektir | Mann–Whitney U (tek yönlü) | Cliff's δ = 0,38 | < 0,001 | **Desteklendi** |
| H3 | Eleştirmen puanı ile küresel satış arasında pozitif ilişki vardır | Spearman ρ | ρ = 0,39 [0,37; 0,41] | < 0,001 | **Desteklendi** |
| H4 | Eleştirmen puanı satışla, kullanıcı puanından daha güçlü ilişkilidir | Bağımlı korelasyon farkı (bootstrap) | Δρ = 0,23 [0,20; 0,25] | 0,002 | **Desteklendi** |
| H5 | Nintendo platformlarında Nintendo'nun kendi oyunları üçüncü taraf oyunlardan çok satar | Mann–Whitney U (tek yönlü) | Cliff's δ = 0,63 | < 0,001 | **Desteklendi** |
| H6 | Yayıncı pazarındaki yoğunlaşma (HHI) zaman içinde monoton bir eğilim gösterir | Mann–Kendall (Kendall τ) | τ = -0,19 | 0,242 | **Desteklenmedi** |

- **H1:** Türün açıkladığı sıra varyansı: %10,9 (orta etki). Japonya payı medyanı en yüksek tür Macera (%94), en düşük tür Yarış (%0).
- **H2:** δ = 0,38 (orta etki): rastgele bir rol yapma oyununun Japonya payının, rastgele başka bir oyununkinden yüksek çıkma olasılığı, düşük çıkma olasılığını 38 puan aşıyor. Medyan Japonya payı: rol yapma %42 (%95 GA %37–%47), diğer türler %0.
- **H3:** ρ = 0,39 (%95 bootstrap GA 0,37–0,41): orta düzeyde, tutarlı pozitif bir sıra ilişkisi. Yüksek puan satışla birlikte gider; ancak nedensellik için kontrol değişkenli regresyona bakılmalı (bkz. model).
- **H4:** Eleştirmen puanı ρ = 0,38, kullanıcı puanı ρ = 0,16; fark 0,23 (%95 GA 0,20–0,25). Olası açıklama: eleştirmen puanı çıkışta (satın alma kararından önce) yayımlanırken kullanıcı puanları büyük ölçüde oyun alındıktan sonra birikiyor.
- **H5:** δ = 0,63 (büyük etki). Medyan Nintendo oyunu 0,90 M, medyan üçüncü taraf oyunu 0,14 M kopya satıyor: 6,4 kat fark.
- **H6:** τ = -0,19: zayıf ve istatistiksel olarak anlamsız azalan eğilim. Ortalama HHI ilk 5 yılda 1.131, son 5 yılda 847; ABD Adalet Bakanlığı ölçütüyle 1.500 altı 'yoğun olmayan' pazar demek. Yoğunlaşma, bir trend izlemek yerine Pokémon (1996) ve Wii Sports (2006) gibi tekil dev çıkışlarla sıçrıyor.

## 4. Kontrollü regresyon: log(satış)

n = 6.791, R² = 0,373 (düzeltilmiş 0,371), HC3 standart hatalar.

| Değişken | Etki (%) | %95 GA | p |
|---|---|---|---|
| PC (Sony'ye göre) | -85,4 | -87,1 … -83,6 | < 0,001 |
| Eleştirmen puanı (+10) | +53,0 | 48,9 … 57,2 | < 0,001 |
| Tür: Strateji (Aksiyon'a göre) | -44,9 | -52,7 … -35,8 | < 0,001 |
| Tür: Macera (Aksiyon'a göre) | -43,1 | -50,9 … -34,1 | < 0,001 |
| Tür: Bulmaca (Aksiyon'a göre) | -43,0 | -55,9 … -26,3 | < 0,001 |
| Taşınabilir konsol | -29,1 | -34,4 … -23,4 | < 0,001 |
| Microsoft platformu (Sony'ye göre) | -27,4 | -32,2 … -22,3 | < 0,001 |
| Tür: Spor (Aksiyon'a göre) | -25,9 | -32,3 … -18,9 | < 0,001 |
| Nintendo platformu (Sony'ye göre) | -20,2 | -25,8 … -14,2 | < 0,001 |
| Tür: Yarış (Aksiyon'a göre) | -15,3 | -24,2 … -5,3 | 0,004 |
| Tür: Simülasyon (Aksiyon'a göre) | +14,7 | -1,4 … 33,4 | 0,076 |
| Tür: Karışık (Aksiyon'a göre) | +12,4 | -2,2 … 29,3 | 0,100 |
| Kullanıcı puanı (+1) | -10,8 | -13,1 … -8,4 | < 0,001 |
| Tür: Rol yapma (Aksiyon'a göre) | -8,1 | -16,7 … 1,3 | 0,090 |
| Tür: Platform (Aksiyon'a göre) | -4,1 | -15,5 … 8,9 | 0,520 |
| Yayıncının geçmiş hit oranı (+1 puan) | +3,5 | 3,2 … 3,7 | < 0,001 |
| Tür: Dövüş (Aksiyon'a göre) | -3,3 | -14,0 … 8,7 | 0,573 |
| Çıkış yılı (+1) | +2,7 | 1,9 … 3,5 | < 0,001 |
| Tür: Nişancı (Aksiyon'a göre) | +0,2 | -8,8 … 10,1 | 0,966 |

## 5. Hit modeli

Eğitim 2000–2010 (n = 10.467, hit oranı %11,3), test 2011–2015 (n = 3.538, hit oranı %12,1).

| Model | ROC-AUC | PR-AUC | Brier | İlk %10 kesinlik | Kaldıraç |
|---|---|---|---|---|---|
| Referans: yayıncının geçmiş hit oranı | 0,810 | 0,327 | 0,092 | %40,2 | 3,3× |
| Lojistik regresyon | 0,865 | 0,536 | 0,077 | %57,2 | 4,7× |
| Gradyan artırma (HistGB) | 0,892 | 0,573 | 0,073 | %57,2 | 4,7× |

Permütasyon önemi (PR-AUC düşüşü):

- Eleştirmen puanı: 0,300 ± 0,006
- Yayıncının geçmiş ort. satışı: 0,185 ± 0,012
- Platform üreticisi: 0,027 ± 0,006
- Konsol nesli: 0,023 ± 0,004
- Taşınabilir konsol: 0,017 ± 0,007
- Tür: 0,014 ± 0,004
