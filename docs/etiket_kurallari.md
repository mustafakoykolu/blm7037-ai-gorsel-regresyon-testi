# Etiket kuralları

Her örnek, bir sayfanın temiz hâli ile bir bozulma uygulanmış hâlinin karşılaştırmasıdır. Etiket bozuk hâle bakılarak verilir.

## Sınıflar

- **Hata:** Kullanıcının bir işlemi yapmasını engelleyen, bilgiyi okunmaz kılan ya da öğeleri üst üste bindiren veya kaybettiren her fark.
- **Kozmetik:** İçerik ve işlev aynı kalır; yalnızca renk tonu, birkaç piksellik konum veya boyut, köşe, gölge ya da yazı kalınlığı değişir.
- **Pozitif sınıf** hatadır. Precision, recall ve F1 hep "hata" sınıfı için hesaplanır.

## Nasıl etiketlenir

1. Temiz ve bozuk görüntü yan yana açılır.
2. Şu üç soru sorulur: Kullanıcı sayfadaki işlemi (gezinme, sepete ekleme, ödeme) hâlâ yapabilir mi? Bütün metin ve fiyatlar okunuyor mu? Hiçbir öğe kaybolmamış ya da başka bir öğenin üstüne binmemiş mi?
3. Üç sorudan birinin cevabı "hayır" ise örnek **hata**, hepsi "evet" ise **kozmetik** olur.
4. Gerekçe tek cümleyle `veri/etiketler.csv` dosyasının `gerekce` sütununa yazılır.

## Dosya biçimi

`veri/etiketler.csv` sütunları: `sayfa, bozulma, etiket, gerekce`. 4 sayfa × 16 bozulma = 64 satır; 32'si hata, 32'si kozmetiktir.

## Etiketleyiciler arası uyuşma

Üç ekip üyesi 64 örneği birbirinden bağımsız etiketler. Uyuşma oranı (üçünün aynı etiketi verdiği örneklerin oranı) rapora yazılır. Uyuşmayan örnek çoğunluk oyuyla karara bağlanır.

1. Her kişi `veri/etiketle.html` dosyasını kendi tarayıcısında açar ve diğerlerine danışmadan 64 örneği etiketler. Örnekler rastgele sırayla gelir, bozulma adı ekranda yazmaz.
2. İnen üç CSV `veri/etiketleme/` klasörüne konur.
3. `python -m arac.uyusma` uyuşma oranını ve Fleiss kappa'yı hesaplar, `sonuclar/uyusma.json` dosyasına yazar.
4. Çoğunluk oyu `veri/etiketler.csv` ile farklıysa etiket düzeltilir ve `python -m arac.degerlendir` yeniden çalıştırılır.
