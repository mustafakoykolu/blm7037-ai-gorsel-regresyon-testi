# Etiket kuralları

Her örnek, bir sayfanın temiz hâli ile bir bozulma uygulanmış hâlinin karşılaştırmasıdır. Etiket bozuk hâle bakılarak verilir.

## Sınıflar

- **Hata:** Kullanıcının bir işlemi yapmasını engelleyen, bilgiyi okunmaz kılan ya da öğeleri üst üste bindiren veya kaybettiren her fark.
- **Kozmetik:** İçerik ve işlev aynı kalır; yalnızca renk tonu, birkaç piksellik konum veya boyut, köşe, gölge ya da yazı kalınlığı değişir. Yerleşim değişse bile bütün öğeler görünür, okunur ve çalışır kalıyorsa fark yine kozmetiktir (ör. `duzen_bozuk`).
- **Pozitif sınıf** hatadır. Precision, recall ve F1 hep "hata" sınıfı için hesaplanır.

## Nasıl etiketlenir

1. Temiz ve bozuk görüntü yan yana açılır.
2. Şu üç soru sorulur: Kullanıcı sayfadaki işlemi (gezinme, sepete ekleme, ödeme) hâlâ yapabilir mi? Bütün metin ve fiyatlar okunuyor mu? Hiçbir öğe kaybolmamış ya da başka bir öğenin üstüne binmemiş mi?
3. Üç sorudan birinin cevabı "hayır" ise örnek **hata**, hepsi "evet" ise **kozmetik** olur.
4. Gerekçe tek cümleyle `veri/etiketler.csv` dosyasının `gerekce` sütununa yazılır.

## Dosya biçimi

`veri/etiketler.csv` sütunları: `sayfa, bozulma, etiket, gerekce`. 4 sayfa × 16 bozulma = 64 satır; 28'i hata, 36'sı kozmetiktir.

## Etiketlemenin yapılışı

Üç ekip üyesi 64 örneği çevrim içi bir toplantıda birlikte değerlendirdi ve her örnek için ortak karar verdi. `veri/etiketler.csv` bu kararları içerir.

- İlk etiketlerden yalnızca `duzen_bozuk` değişti (4 örnek, hata → kozmetik): sayfa daralıyor ama yukarıdaki üç sorunun cevabı da "evet".
- Etiketler bağımsız verilmediği için uyuşma oranı ve Fleiss kappa hesaplanmadı. Raporda bu, sınırlılık olarak yazılır.
- Bağımsız etiketleme ileride yapılırsa: her kişi `veri/etiketle.html` formunu kendi bilgisayarında doldurur, üç CSV `veri/etiketleme/` klasörüne konur ve `python -m arac.uyusma` çalıştırılır.
