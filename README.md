# 🎮 Video Oyunu Satışları Analizi

[![CI](https://github.com/FerhatAkyuz/video-game-sales-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/FerhatAkyuz/video-game-sales-analysis/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-3776AB)
![Lisans](https://img.shields.io/badge/lisans-MIT-green)

![Özet](figures/00_ozet.png)

1980–2016 arasında en az 100 bin kopya satmış **16.598 video oyununun** bölgesel satışları,
Metacritic puanları ve yayıncı bilgileriyle; oyun pazarının nasıl büyüyüp yoğunlaştığını,
bölgelerin neden farklı oyunlar sevdiğini, eleştirmen puanının satışa gerçekte ne kadar etki
ettiğini ve bir oyunun "hit" olacağının önceden kestirilip kestirilemeyeceğini inceleyen uçtan uca bir
veri analizi projesi.

---

## İçindekiler

1. [Amaç ve araştırma soruları](#1-amaç-ve-araştırma-soruları)
2. [Veri](#2-veri)
3. [Yöntem](#3-yöntem)
4. [Bulgular](#4-bulgular)
5. [Hipotez testleri](#5-hipotez-testleri)
6. [Hit tahmin modeli](#6-hit-tahmin-modeli)
7. [Sınırlılıklar](#7-sınırlılıklar)
8. [Kurulum ve kullanım](#8-kurulum-ve-kullanım)
9. [Proje yapısı](#9-proje-yapısı)

---

## 1. Amaç ve araştırma soruları

Oyun sektörü, birkaç dev yapımın gelirin büyük kısmını topladığı, bölgelere göre zevklerin keskin
biçimde ayrıştığı ve bir oyunun kaderinin çıkış haftasında belirlendiği bir pazar. Bu proje, bir
yayıncının ya da pazar analistinin soracağı somut sorulara **istatistiksel olarak savunulabilir**
yanıtlar arıyor:

| # | Soru | Bölüm |
|---|---|---|
| S1 | Pazar 36 yılda nasıl evrildi? Büyüme kimden geldi? | [4.1](#41-pazarın-evrimi) |
| S2 | Bölgeler aynı oyunları mı seviyor? Japonya gerçekten "farklı" mı? | [4.2](#42-bölgelerin-tür-tercihleri) |
| S3 | Satışlar ne kadar eşitsiz dağılıyor? | [4.3](#43-kazanan-çoğunu-alır) |
| S4 | Bir konsolun ömrü nasıl bir eğri izliyor? | [4.4](#44-platform-yaşam-döngüsü) |
| S5 | Pazar birkaç yayıncının elinde mi? | [4.5](#45-yayıncılar-ve-pazar-yoğunlaşması) |
| S6 | Eleştirmen puanı satışı ne kadar etkiliyor, kullanıcı puanından farkı ne? | [4.6](#46-puanlar-ve-satış) |
| S7 | Platform sahibinin kendi oyunları neden daha çok satıyor? | [4.7](#47-birinci-taraf-avantajı) |
| S8 | Bir oyunun 1 milyonu geçeceği, çıkış anındaki bilgilerle öngörülebilir mi? | [6](#6-hit-tahmin-modeli) |

Her bulgu iki soruya yanıt verecek şekilde raporlanıyor: **"fark var mı?"** (p değeri) ve **"fark ne
kadar büyük?"** (etki büyüklüğü ve güven aralığı). 16 bin gözlemli bir veride neredeyse her fark
"anlamlı" çıkar; asıl bilgi etkinin büyüklüğündedir.

## 2. Veri

| Kaynak | İçerik | Kayıt |
|---|---|---|
| [Video Game Sales](https://www.kaggle.com/datasets/gregorut/videogamesales) (VGChartz kazıması) | Ad, platform, yıl, tür, yayıncı, Kuzey Amerika / Avrupa / Japonya / diğer satışları | 16.598 |
| [Video Game Sales with Ratings](https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings) (Aralık 2016) | Metacritic eleştirmen puanı (0–100), kullanıcı puanı (0–10), ESRB sınıfı | 16.715 |

İki kaynak `(oyun adı, platform)` anahtarıyla birleştirildi; satırların **%99,6'sı** eşleşti. Satış
rakamları tek bir kaynaktan (ilki) alındı, ikinciden yalnızca puanlar ve ESRB eklendi.

| Özellik | Değer |
|---|---|
| Oyun / platform / yayıncı / tür | 16.598 / 31 / 578 / 12 |
| Toplam satış | **8,9 milyar kopya** |
| Eleştirmen puanı olan oyun | 8.042 (%48) |
| Kullanıcı puanı olan oyun | 7.491 (%45; `tbd` değerleri eksik sayıldı) |
| Yılı eksik oyun | 271 (zaman analizlerinden çıkarıldı) |

Türetilen değişkenler: bölge payları, platform üreticisi / nesli / taşınabilirliği, birinci taraf
(yayıncı = platform sahibi) bayrağı ve yayıncının **yalnızca önceki yıllardaki** başarısı. Ayrıntılar
ve sağlama toplamları için [`data/README.md`](data/README.md).

## 3. Yöntem

| Sorun | Neden önemli | Bu projede yapılan |
|---|---|---|
| Satış dağılımı aşırı çarpık (Gini 0,72) | Ortalama birkaç dev oyuna göre şişer; t-testi varsayımları çöker | Medyan, **sıra temelli testler** (Kruskal–Wallis, Mann–Whitney U, Spearman) ve log(satış) |
| Büyük örneklem | Önemsiz farklar da p < 0,001 verir | Her testte **etki büyüklüğü**: ε², Cliff's δ, ρ ve bootstrap **%95 güven aralığı** |
| Altı hipotez birlikte test ediliyor | Yanlış pozitif riski birikir | **Holm** çoklu test düzeltmesi |
| Puan etkisi tür, platform, yayıncıyla karışıyor | Ham korelasyon nedensellik değildir | Kontrol değişkenli **OLS regresyon**, HC3 dayanıklı standart hatalar |
| Model gelecekten öğrenebilir | Rastgele bölme 2015 bilgisini 2005 tahminine sızdırır | **Zamana göre bölme** (2000–2010 eğitim, 2011–2015 test) ve yalnızca geçmişe bakan yayıncı özellikleri |
| Hitler azınlıkta (%12) | Doğruluk ve ROC-AUC yanıltıcı olabilir | **PR-AUC**, ilk %10 kesinlik, Brier skoru ve kalibrasyon |

**Etki büyüklüklerini okuma rehberi**

| Ölçü | Ne anlatır | Küçük | Orta | Büyük |
|---|---|---|---|---|
| ε² (Kruskal–Wallis) | Grupların açıkladığı sıra varyansı | 0,01 | 0,08 | 0,26 |
| Cliff's δ | İki gruptan rastgele seçilen gözlemlerden birinin büyük çıkma olasılığı farkı (−1…1) | 0,15 | 0,33 | 0,47 |
| Spearman ρ | Monoton (sıra) ilişkinin gücü | 0,1 | 0,3 | 0,5 |

## 4. Bulgular

### 4.1 Pazarın evrimi

![Pazar evrimi](figures/01_pazar_evrimi.png)

- Fiziksel oyun pazarı **2008'de 678 milyon kopya** ile zirve yaptı; Wii ve DS'in açtığı "herkes
  için oyun" dönemi (7. nesil) tarihin en büyük hacmini üretti.
- Çıkan oyun sayısı 1990'ların başındaki birkaç düzineden 2009'da **1.431'e** çıktı. Ancak oyun
  başına ortalama satış **2,15 M'den (1985–1994) 0,51 M'ye (2006–2015)** düştü: pazar büyüdü ama
  pasta çok daha fazla oyun arasında bölündü.
- **Japonya'nın payı 1990'larda %29 iken 2010–2015'te %12'ye** geriledi. Toplamın neredeyse yarısı
  (%49) Kuzey Amerika'dan geliyor.
- 2010 sonrası düşüşü yorumlarken dikkat: veri **yalnızca fiziksel perakende** satışlarını
  içeriyor. Bu dönemde satışların önemli bir kısmı dijital mağazalara kaydı (bkz. [Sınırlılıklar](#7-sınırlılıklar)).

### 4.2 Bölgelerin tür tercihleri

![Bölge × tür](figures/02_bolge_tur_uzmanlasmasi.png)

Isı haritasındaki **konum katsayısı (location quotient)**, bir türün bir bölgedeki payını dünya
payına böler. 1× dünya ortalaması demek; 2× "bu bölge bu türe dünya ortalamasının iki katı ilgi
gösteriyor" demek.

- **Japonya rol yapma oyunlarında 2,62×** uzmanlaşmış: Japon satışlarının %27'si RYO iken dünyada
  bu oran %10. Strateji (1,95×), bulmaca (1,62×) ve macera (1,51×) da Japonya'da güçlü.
- Tersine Japonya **nişancı oyunlarına neredeyse kapalı (0,25×)**: dünya satışlarının %12'sini
  yapan tür, Japonya'da %3'te kalıyor. Yarış (0,54×) ve aksiyon (0,63×) da zayıf.
- Kuzey Amerika ve Avrupa birbirine çok benzer (tüm türlerde 0,7×–1,2× arası); "Batı pazarı" tek
  bir pazar gibi davranıyor. Avrupa yarışta (1,19×), Kuzey Amerika nişancıda (1,14×) öne çıkıyor.
- Dikkat çekici bir ayrıntı: **macera türündeki oyunların yarısı yalnızca Japonya'da satılmış** —
  büyük kısmı PSP ve PS2'deki, Batı'ya hiç çıkmamış görsel romanlar.

Bu fark tesadüf değil: Kruskal–Wallis testinde tür, oyunların Japonya payındaki sıra varyansının
**%10,9'unu** açıklıyor (ε² = 0,11, orta etki; [H1](#5-hipotez-testleri)).

### 4.3 Kazanan çoğunu alır

![Satış yoğunlaşması](figures/05_satis_yogunlasmasi.png)

- **Gini katsayısı 0,72** (0 = herkes eşit satıyor, 1 = tek oyun her şeyi satıyor). Bu, ülkelerin
  gelir dağılımında görülen değerlerin çok üstünde bir eşitsizlik.
- En çok satan **%1'lik dilim satışların %21'ini**, **%10'luk dilim %59'unu** yapıyor. Alttaki
  yarı ise yalnızca **%6,5** alıyor.
- **1 milyonu geçen oyunlar (hitler) tüm oyunların %12,5'i, ama satışların %64'ü.**
- Medyan oyun **170 bin** kopya satarken ortalama **537 bin**: ortalama, birkaç devin etkisiyle
  medyanın üç katından fazla. Analizlerde ortalama yerine medyan ve sıra temelli testlerin
  kullanılmasının sebebi bu dağılım.

### 4.4 Platform yaşam döngüsü

![Platform yaşam döngüsü](figures/03_platform_yasam_dongusu.png)

Toplam 150 M kopyayı aşan 16 konsolun her birinin yıllık yazılım satışı, kendi ömür boyu toplamına
bölünerek aynı ölçeğe getirildi.

- Medyan konsol yazılım satışlarının **yarısını ilk 3–4 yılda** yapıyor; ilk 5 yıl ömür boyu
  satışların **%72'sini** oluşturuyor.
- **Wii** keskin bir zirve ve hızlı bir düşüş gösteriyor (3. yılda %23, sonra hızla sönüyor).
  **Xbox 360** ise daha geç zirve yapıp uzun bir kuyruk çiziyor.
- Yayıncılar için pratik anlamı: bir platforma oyun yatırımı, platformun ilk yarısında yapılmalı.
  Döngünün sonundaki bir çıkış, kurulu kullanıcı tabanı ne kadar büyük olursa olsun daralan bir
  pazara giriyor.

### 4.5 Yayıncılar ve pazar yoğunlaşması

![Yayıncılar](figures/04_yayinci_yogunlasmasi.png)

- **Nintendo tek başına tüm satışların %20'sini** yapıyor ve oyunlarının **%48'i** 1 milyonu
  geçiyor. Electronic Arts daha fazla oyun çıkarmasına rağmen (1.351 / 703) payı %12,5, hit oranı
  %25'te kalıyor.
- Buna karşın pazar bir bütün olarak **yoğun değil**: yıllık Herfindahl–Hirschman Endeksi ortalaması
  941. ABD Adalet Bakanlığı ölçütüne göre 1.500'ün altı "yoğun olmayan pazar" sayılıyor.
- HHI'nin 1.500'ü aştığı yalnızca iki yıl var: **1996 (Pokémon Red/Blue)** ve **2006 (Wii Sports)**.
  Bu sıçramalar trend değil, tek bir dev yapımın etkisi. Zaman içinde monoton bir yoğunlaşma
  eğilimi istatistiksel olarak **desteklenmedi** ([H6](#5-hipotez-testleri): τ = −0,19, p = 0,24).

### 4.6 Puanlar ve satış

![Puan ve satış](figures/06_puan_ve_satis.png)

- Eleştirmen puanıyla satış arasında **orta düzeyde, tutarlı** bir ilişki var: Spearman
  **ρ = 0,39** (%95 GA 0,37–0,41). 90+ puan alan oyunların medyan satışı **5 milyonu** buluyor;
  50 puan civarında bu rakam 100–150 bin.
- **Kullanıcı puanı çok daha zayıf** bir sinyal: ρ = 0,16. Aradaki fark (Δρ = 0,23, %95 GA
  0,20–0,25) bootstrap ile anlamlı ([H4](#5-hipotez-testleri)). Olası açıklama: eleştirmen puanı
  satın alma kararından *önce*, kullanıcı puanı ise oyun alındıktan *sonra* oluşuyor.

Ancak ham korelasyon yanıltabilir: büyük yayıncılar hem iyi puan alan hem de iyi pazarlanan oyunlar
çıkarıyor. Bu yüzden tür, platform, yayıncı geçmişi ve yılı sabit tutan bir regresyon kuruldu:

![Regresyon](figures/07_regresyon_etkileri.png)

| Değişken | Satışa etkisi (diğer her şey sabitken) | %95 GA |
|---|---|---|
| **Eleştirmen puanı +10** | **+%53** | +%49 … +%57 |
| Yayıncının geçmiş hit oranı +1 puan | +%3,5 | +%3,2 … +%3,7 |
| Kullanıcı puanı +1 | **−%11** | −%13 … −%8 |
| Taşınabilir konsol | −%29 | −%34 … −%23 |
| PC (Sony'ye göre) | −%85 | −%87 … −%84 |
| Strateji / macera / bulmaca türü (aksiyona göre) | −%43 … −%45 | |

*n = 6.791 oyun, R² = 0,37, log(satış) üzerine OLS, HC3 dayanıklı standart hatalar.*

**Nasıl okunur?** Katsayılar log ölçeğinde tahmin edilip yüzdeye çevrildi: aynı türde, aynı
platformda, aynı geçmişe sahip bir yayıncının çıkardığı iki oyundan Metacritic'te 10 puan önde olanı
ortalama **%53 daha fazla** satıyor.

**İlginç bir ayrıntı:** eleştirmen puanı sabitken kullanıcı puanının etkisi *negatif*. Bunun olası
açıklaması, çok satan oyunların daha geniş ve daha eleştirel bir kitleye ulaşması ve "puan
bombardımanı" gibi tepkilere daha açık olması. Yani ilişki büyük olasılıkla ters yönde: çok satmak
düşük kullanıcı puanı getiriyor, tersi değil. PC'deki −%85 ise büyük ölçüde ölçüm kaynaklı; PC
satışları ağırlıkla dijital ve bu veride yok.

### 4.7 Birinci taraf avantajı

![Birinci taraf](figures/08_birinci_taraf.png)

- Nintendo konsollarında Nintendo'nun kendi oyunlarının medyan satışı **0,90 M**, üçüncü taraf
  oyunlarınınki **0,14 M**: **6,4 kat** fark. Cliff's δ = 0,63, yani **büyük etki** ([H5](#5-hipotez-testleri)).
- Sony (0,34 M / 0,18 M) ve Microsoft (0,51 M / 0,20 M) platformlarında da platform sahibi önde,
  ama fark Nintendo'daki kadar büyük değil.
- Nintendo'nun avantajı, donanımı satan oyunları (Mario, Pokémon, Zelda) kendisinin yapmasından
  geliyor. Tüm zamanların en çok satan 20 oyununun 17'si Nintendo'nun:

![En çok satanlar](figures/11_en_cok_satanlar.png)

## 5. Hipotez testleri

Altı hipotez önceden tanımlandı ve **Holm düzeltmesiyle** birlikte test edildi.

| # | Hipotez | Test | Etki büyüklüğü | p (Holm) | Sonuç |
|---|---|---|---|---|---|
| H1 | Japonya'dan alınan satış payı türe göre farklıdır | Kruskal–Wallis | ε² = 0,11 (orta) | < 0,001 | ✅ Desteklendi |
| H2 | Rol yapma oyunlarının Japonya payı diğerlerinden yüksektir | Mann–Whitney U (tek yönlü) | δ = 0,38 (orta) | < 0,001 | ✅ Desteklendi |
| H3 | Eleştirmen puanı ile satış pozitif ilişkilidir | Spearman | ρ = 0,39 [0,37; 0,41] | < 0,001 | ✅ Desteklendi |
| H4 | Eleştirmen puanı, kullanıcı puanından güçlü bir satış göstergesidir | Bağımlı korelasyon farkı (bootstrap) | Δρ = 0,23 [0,20; 0,25] | 0,002 | ✅ Desteklendi |
| H5 | Nintendo platformlarında Nintendo oyunları daha çok satar | Mann–Whitney U (tek yönlü) | δ = 0,63 (büyük) | < 0,001 | ✅ Desteklendi |
| H6 | Yayıncı yoğunlaşması (HHI) zaman içinde monoton bir eğilim izler | Mann–Kendall | τ = −0,19 | 0,242 | ❌ Desteklenmedi |

**p değeri ve etki büyüklüğü neden birlikte?** H3'teki p < 0,001 yalnızca "ilişkinin sıfır olma
ihtimali çok düşük" der. ρ = 0,39 ise ilişkinin *ne kadar güçlü* olduğunu söyler: puan, satıştaki
sıralamanın önemli ama sınırlı bir kısmını açıklıyor. H6'nın reddedilmesi de bir bulgu: "pazar
giderek birkaç devin eline geçiyor" sezgisi bu veride doğrulanmıyor.

## 6. Hit tahmin modeli

**Soru:** Bir oyun çıktığı hafta, elimizdeki bilgilerle 1 milyon kopyayı geçip geçmeyeceğini kestirebilir miyiz?

**Kurulum**

- **Hedef:** küresel satış ≥ 1 M (hit). Test yıllarında oyunların %12,1'i hit.
- **Özellikler (yalnızca çıkış anında bilinenler):** tür, platform üreticisi ve nesli, taşınabilirlik,
  platformun yaşı, birinci taraf olması, ESRB sınıfı, eleştirmen puanı (çıkış haftasında yayımlanır)
  ve yayıncının **o yıldan önceki** oyun sayısı, hit oranı ve ortalama satışı.
- **Zamana göre bölme:** 2000–2010 eğitim (10.467 oyun), 2011–2015 test (3.538 oyun). Model, test
  yıllarından hiçbir bilgi görmüyor; gerçek hayattaki gibi geçmişten geleceği tahmin ediyor.
- **Referans model:** yalnızca yayıncının geçmiş hit oranı. "Büyük yayıncının oyunu tutar" sezgisi.

![Model performansı](figures/09_hit_modeli.png)

| Model | ROC-AUC | PR-AUC | Brier | İlk %10'da isabet | Rastgeleye göre |
|---|---|---|---|---|---|
| Referans: yayıncı geçmişi | 0,810 | 0,327 | 0,092 | %40 | 3,3× |
| Lojistik regresyon | 0,865 | 0,536 | 0,077 | %57 | 4,7× |
| **Gradyan artırma (HistGB)** | **0,892** | **0,573** | **0,073** | **%57** | **4,7×** |

**Metrikler ne anlatıyor?**

- **ROC-AUC 0,89:** rastgele bir hit ile rastgele bir hit olmayan oyun verildiğinde model, %89
  olasılıkla hite daha yüksek puan veriyor.
- **PR-AUC 0,57:** hitler azınlık olduğu için asıl ölçü bu. Rastgele bir tahminin PR-AUC'si hit
  oranına (0,12) eşittir; model bunun yaklaşık 4,7 katında.
- **İlk %10'da %57 isabet:** modelin en çok güvendiği 353 oyunun 202'si gerçekten 1 milyonu geçti.
  Rastgele seçimde bu sayı ~43 olurdu.
- **Kalibrasyon:** model "%30 ihtimalle hit" dediğinde, o gruptaki oyunların gerçekten yaklaşık
  %30'u hit oluyor. Olasılıklar karar vermek için güvenilir.

![Özellik önemi](figures/10_ozellik_onemi.png)

**Permütasyon önemi**, bir özellik karıştırılıp bozulduğunda performansın ne kadar düştüğünü ölçer.
İki sinyal öne çıkıyor: **eleştirmen puanı** (PR-AUC'yi 0,30 düşürüyor) ve **yayıncının geçmiş
satışları** (0,19). Tür ve platform bilgisi, bu ikisi bilindikten sonra çok az ek bilgi taşıyor.

Model en kötü hatalarını *beklenmedik* hitlerde yapıyor: *Farming Simulator 2015*, *Zumba Fitness 2*,
*Plants vs. Zombies* (DS) veya *Dead Island* gibi, geçmişi zayıf yayıncılardan çıkıp eleştirmen puanı
olmayan oyunlar.
Tüm test tahminleri: [`reports/hit_tahminleri_2011_2015.csv`](reports/hit_tahminleri_2011_2015.csv).

## 7. Sınırlılıklar

- **Yalnızca fiziksel satış.** VGChartz dijital mağazaları (Steam, PlayStation Store, eShop) kapsamıyor.
  2010 sonrası düşüşün ve PC'nin düşük görünmesinin bir kısmı bundan kaynaklanıyor.
- **Tahmini rakamlar.** VGChartz verileri resmi değil, perakende örneklemlerine dayalı tahminler.
- **Hayatta kalan yanlılığı.** Liste yalnızca en az 100 bin kopya satan oyunları içeriyor. Model,
  "listeye girmiş oyunlar arasında hangisi 1 milyonu geçer" sorusunu yanıtlıyor; başarısız olup
  hiç listelenmeyen oyunları görmüyor.
- **Nedensellik.** Regresyon karıştırıcıları azaltır ama ortadan kaldırmaz. Pazarlama bütçesi
  gibi gözlenmeyen bir değişken hem puanı hem satışı etkiliyor olabilir. +%53, nedensel bir etkinin
  üst sınırı olarak okunmalı.
- **Zaman kapsamı.** 2016 yarım kazındığı için zaman serileri 2015'te bitiyor.

## 8. Kurulum ve kullanım

```bash
git clone https://github.com/FerhatAkyuz/video-game-sales-analysis.git
cd video-game-sales-analysis
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt -e .

python -m vgsales download            # ham veriyi doğrula (depoda zaten var)
python -m vgsales run                 # tüm analiz: grafikler + reports/ (~15 sn)
python -m vgsales summary             # hipotez sonuçlarını terminalde özetle
python -m vgsales predict "Skyrim"    # test yıllarındaki bir oyunun hit olasılığı
pytest                                # 35 test
```

```text
$ python -m vgsales predict "Grand Theft Auto V"
Grand Theft Auto V (PS4, 2014): hit olasılığı %96 · gerçek satış 11,99 M ✓ hit
Grand Theft Auto V (XOne, 2014): hit olasılığı %96 · gerçek satış 5,08 M ✓ hit
Grand Theft Auto V (PS3, 2013): hit olasılığı %92 · gerçek satış 21,39 M ✓ hit
Grand Theft Auto V (X360, 2013): hit olasılığı %91 · gerçek satış 16,38 M ✓ hit
Grand Theft Auto V (PC, 2015): hit olasılığı %45 · gerçek satış 1,08 M ✓ hit
```

Adım adım ilerleyen, çalıştırılmış hâliyle GitHub'da okunabilen bir keşif defteri:
[`notebooks/01_kesifsel_analiz.ipynb`](notebooks/01_kesifsel_analiz.ipynb).

Tüm sayılar `reports/results.json`'dan gelir; [`reports/rapor.md`](reports/rapor.md) aynı dosyadan
otomatik üretilir. Grafikler 2400 px genişliğinde, 200 dpi.

## 9. Proje yapısı

```
video-game-sales-analysis/
├── data/
│   ├── raw/                    ham CSV'ler (MD5 doğrulamalı)
│   └── README.md               kaynaklar, sütunlar, bilinen sınırlar
├── src/vgsales/
│   ├── config.py               yollar, platform meta verisi, sabitler
│   ├── data.py                 indirme, temizleme, birleştirme, sızıntısız yayıncı geçmişi
│   ├── analysis.py             pazar, konum katsayısı, Gini/Lorenz, HHI, yaşam döngüsü
│   ├── stats.py                hipotez testleri, etki büyüklükleri, bootstrap, Holm, OLS
│   ├── model.py                zamana göre bölünmüş hit modeli ve değerlendirme
│   ├── viz.py                  yayın kalitesinde grafikler
│   ├── pipeline.py             uçtan uca çalıştırma
│   ├── report.py               results.json → rapor.md
│   └── __main__.py             komut satırı
├── notebooks/
│   └── 01_kesifsel_analiz.ipynb adım adım keşifsel analiz (çalıştırılmış)
├── figures/                    12 grafik
├── reports/                    results.json · rapor.md · hit tahminleri
├── tests/                      35 test (veri bütünlüğü, sızıntı, istatistik, model, CLI)
└── .github/workflows/ci.yml    Python 3.10 / 3.11 / 3.12
```

## Lisans

Kod MIT lisanslıdır. Veri setleri ilgili Kaggle sayfalarındaki koşullara tabidir; satış rakamları
VGChartz'a, puanlar Metacritic'e aittir.
