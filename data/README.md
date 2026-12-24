# Veri

| Dosya | Kaynak | Satır | MD5 |
|---|---|---|---|
| `raw/vgsales.csv` | Gregory Smith, *Video Game Sales* (Kaggle) — VGChartz kazıması. [Yansı](https://github.com/ansegura7/DataViz_VideoGameSales) | 16.598 | `67fa6f5efdc100db4586aa80556e8620` |
| `raw/games_ratings_2016.csv` | Rush Kirubi, *Video Game Sales with Ratings* (Kaggle, 22 Aralık 2016) — VGChartz + Metacritic + ESRB. [Yansı](https://github.com/5hraddha/ice-video-games-sales-analysis) | 16.715 | `7b2ca70345c75db9b634fe54ed0d42e2` |

Dosyalar depoda tutulur; `python -m vgsales download` ile yeniden indirilip sağlama toplamı
doğrulanabilir. Kaggle'a doğrudan erişim gerektirmemek için GitHub'daki birebir yansılar kullanılır
(MD5 değerleri Zenodo'daki Kaggle arşiviyle aynıdır).

## Sütunlar (işlenmiş veri)

| Sütun | Açıklama |
|---|---|
| `Name`, `Platform`, `Year`, `Genre`, `Publisher` | Oyun bilgileri (`Genre_TR`: Türkçe tür adı) |
| `NA_Sales`, `EU_Sales`, `JP_Sales`, `Other_Sales` | Bölgesel satış, milyon kopya |
| `Global` | Bölgesel satışların toplamı (ham `Global_Sales` ile en fazla 0,02 M yuvarlama farkı) |
| `*_Share` | Bölgenin oyunun satışındaki payı |
| `Maker`, `Generation`, `Handheld` | Platform üreticisi, konsol nesli, taşınabilir mi |
| `FirstParty` | Yayıncı platform sahibi mi (Nintendo / Sony Computer Entertainment / Microsoft Game Studios) |
| `Critic`, `UserScore`, `ESRB` | Metacritic eleştirmen (0–100), kullanıcı (0–10) puanı; ESRB sınıfı |
| `pub_prior_*` | Yayıncının **önceki yıllardaki** oyun sayısı, hit oranı ve ortalama satışı (sızıntısız) |

## Bilinen sınırlar

- **Yalnızca fiziksel perakende.** Dijital satışlar (Steam, PlayStation Store, eShop…) yok. 2010
  sonrası düşüşün bir kısmı pazarın küçülmesi değil, satışların ölçülmeyen kanala kaymasıdır.
  PC oyunlarının satışları bu nedenle özellikle eksik görünür.
- **VGChartz tahminleri.** Rakamlar resmi değil; perakende örneklemlerine dayalı tahminlerdir.
- **2016 eksik.** Veri yıl ortasında kazındığı için 2016 yarımdır; 2017 ve 2020 yalnızca 4 kayıt
  içerir. Zaman serileri 2015'te biter.
- **100 bin eşiği.** Yalnızca en az 100 bin kopya satan oyunlar (ve bazı istisnalar) listededir;
  bu bir *hayatta kalan yanlılığı*dır — başarısız oyunların büyük kısmı hiç görünmez. Hit modeli
  bu yüzden "listeye girmiş oyunlar arasında hangisi 1 M'yi geçer" sorusunu yanıtlar.
- **Puanlar 2016 anlık görüntüsü.** Kullanıcı puanları zaman içinde değişir; eleştirmen puanı ise
  çoğunlukla çıkış haftasında sabitlenir.
