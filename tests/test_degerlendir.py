"""Eşik seçimi, bölme ve sonuç sayfası için testler (elle hazırlanmış küçük veriyle)."""

import numpy as np
import pytest

from arac import degerlendir


def test_mukemmel_ayrilan_veride_f1_bir():
    skorlar = np.array([0.1, 0.2, 0.3, 0.7, 0.8, 0.9])
    y = np.array([0, 0, 0, 1, 1, 1])
    esik = degerlendir.esik_sec(skorlar, y)
    assert esik == pytest.approx(0.5)
    assert degerlendir.olc(y, skorlar > esik)["f1"] == 1


def test_esitlikte_buyuk_esik_secilir():
    # 0.25 ve 0.55 eşikleri aynı F1'i (2/3) verir; daha az yanlış alarm veren büyük eşik seçilmeli.
    skorlar = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6])
    y = np.array([0, 0, 1, 0, 0, 1])
    assert degerlendir.esik_sec(skorlar, y) == pytest.approx(0.55)


def test_bolme_32_32_ve_tabakali():
    y = np.array([1] * 32 + [0] * 32)
    kal, test = degerlendir.bol(y, 42)
    assert len(kal) == 32 and len(test) == 32
    assert y[kal].sum() == 16 and y[test].sum() == 16
    assert set(kal).isdisjoint(test)


def test_ayni_tohum_ayni_bolme():
    y = np.array([1] * 32 + [0] * 32)
    assert np.array_equal(degerlendir.bol(y, 7)[0], degerlendir.bol(y, 7)[0])
    assert not np.array_equal(degerlendir.bol(y, 7)[0], degerlendir.bol(y, 8)[0])


def test_gorulmemis_bozulmada_tur_disarida_kalir():
    # "c" türü dışarıdayken eşik 0.5 olur ve c'nin hataları kaçar; c eşik seçimine karışsaydı F1 1 olurdu.
    bozulma = np.repeat(["a", "b", "c"], 2)
    y = np.array([0, 0, 1, 1, 1, 1])
    skor = dict.fromkeys(degerlendir.YONTEMLER, np.array([0.1, 0.2, 0.8, 0.9, 0.3, 0.4]))
    sonuc = degerlendir.gorulmemis_bozulma(skor, y, bozulma)["SSIM"]
    assert sonuc["karisiklik"][1] == [2, 2]
    assert sonuc["auc"] == 1


def test_sonuc_sayfasi_acilir():
    from arac.sonuc_sayfasi import app

    yanit = app.test_client().get("/")
    metin = yanit.get_data(as_text=True)
    assert yanit.status_code == 200
    assert "Toplu sonuçlar" in metin
    assert "<table" in metin and "DINOv2" in metin
