"""Etiket uyuşması için testler (elle hazırlanmış küçük veriyle)."""

import pytest

from arac.uyusma import uyusma_hesapla

ORTAK = {("a", str(i)): e for i, e in enumerate(["hata", "hata", "kozmetik", "kozmetik"])}


def test_tam_uyusma():
    sonuc = uyusma_hesapla([ORTAK, ORTAK, ORTAK], ORTAK)
    assert sonuc["uyusma_orani"] == 1 and sonuc["fleiss_kappa"] == pytest.approx(1)
    assert sonuc["uyusmayanlar"] == [] and sonuc["etiketler_csv_ile_farkli"] == []


def test_bir_ornekte_uyusmazlik():
    farkli = {**ORTAK, ("a", "0"): "kozmetik"}
    sonuc = uyusma_hesapla([ORTAK, ORTAK, farkli], ORTAK)
    assert sonuc["uyusma_orani"] == 0.75
    assert sonuc["fleiss_kappa"] == pytest.approx(23 / 35)  # elle: P = 5/6, Pe = 74/144
    assert sonuc["uyusmayanlar"] == [["a", "0"]]
    assert uyusma_hesapla([ORTAK, farkli, farkli], ORTAK)["etiketler_csv_ile_farkli"] == [["a", "0"]]


def test_eksik_etikette_durur():
    with pytest.raises(ValueError):
        uyusma_hesapla([ORTAK, ORTAK, {**ORTAK, ("a", "0"): ""}], ORTAK)
