"""Üç kişinin bağımsız etiketlerinden uyuşma oranını ve Fleiss kappa'yı hesaplar, sonuclar/uyusma.json'a yazar."""

import csv
import json

from arac import ayarlar

ETIKETLEME_KLASORU = ayarlar.KOK / "veri" / "etiketleme"
SINIFLAR = ("hata", "kozmetik")


def etiket_dosyasi_oku(yol):
    """Bir kişinin CSV dosyasını (sayfa, bozulma) -> etiket sözlüğüne çevirir."""
    with open(yol, encoding="utf-8-sig") as f:
        return {(s["sayfa"], s["bozulma"]): s["etiket"] for s in csv.DictReader(f)}


def uyusma_hesapla(kisiler, ortak):
    """kisiler: her kişinin sözlüğü; ortak: etiketler.csv'deki etiketler. Eksik ya da geçersiz etikette durur."""
    for kisi in kisiler:
        if set(kisi) != set(ortak) or not set(kisi.values()) <= set(SINIFLAR):
            raise ValueError("Her dosyada aynı örneklerin tümü 'hata' ya da 'kozmetik' olarak etiketlenmeli.")
    n, k = len(ortak), len(kisiler)
    sayimlar = {o: [sum(kisi[o] == s for kisi in kisiler) for s in SINIFLAR] for o in ortak}
    # Fleiss kappa: gözlenen ikili uyuşmanın, rastlantıyla beklenen uyuşmadan ne kadar yüksek olduğu.
    gozlenen = sum((sum(c * c for c in s) - k) / (k * (k - 1)) for s in sayimlar.values()) / n
    beklenen = sum((sum(s[i] for s in sayimlar.values()) / (n * k)) ** 2 for i in range(len(SINIFLAR)))
    cogunluk = {o: SINIFLAR[s.index(max(s))] for o, s in sayimlar.items()}
    return {
        "kisi_sayisi": k,
        "ornek_sayisi": n,
        "uyusma_orani": sum(max(s) == k for s in sayimlar.values()) / n,
        "fleiss_kappa": (gozlenen - beklenen) / (1 - beklenen) if beklenen < 1 else 1.0,
        "uyusmayanlar": [list(o) for o, s in sayimlar.items() if max(s) < k],
        "etiketler_csv_ile_farkli": [list(o) for o in ortak if cogunluk[o] != ortak[o]],
    }


def main():
    dosyalar = sorted(ETIKETLEME_KLASORU.glob("*.csv"))
    if len(dosyalar) != 3:
        raise SystemExit(f"{ETIKETLEME_KLASORU} içinde 3 CSV olmalı, {len(dosyalar)} bulundu.")
    ortak = {(s["sayfa"], s["bozulma"]): s["etiket"] for s in ayarlar.etiketleri_oku()}
    metin = json.dumps(uyusma_hesapla([etiket_dosyasi_oku(d) for d in dosyalar], ortak), indent=2, ensure_ascii=False)
    (ayarlar.SONUC_KLASORU / "uyusma.json").write_text(metin, encoding="utf-8")
    print(metin)


if __name__ == "__main__":
    main()
