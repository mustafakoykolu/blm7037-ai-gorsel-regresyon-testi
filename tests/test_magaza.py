"""Mağaza sayfaları, bozulmalar ve etiket dosyası için testler."""

import csv
from pathlib import Path

import pytest

from magaza.app import BOZULMALAR, app

SAYFALAR = ["/", "/urunler", "/urun/1", "/sepet"]
ETIKETLER = Path(__file__).parent.parent / "veri" / "etiketler.csv"


@pytest.fixture
def istemci():
    return app.test_client()


@pytest.mark.parametrize("adres", SAYFALAR)
def test_sayfa_acilir(istemci, adres):
    yanit = istemci.get(adres)
    assert yanit.status_code == 200
    assert "Köşe Kitapçı" in yanit.get_data(as_text=True)


@pytest.mark.parametrize("adres", SAYFALAR)
@pytest.mark.parametrize("bozulma", BOZULMALAR)
def test_bozulma_body_sinifini_ekler(istemci, adres, bozulma):
    yanit = istemci.get(adres, query_string={"bozulma": bozulma})
    assert yanit.status_code == 200
    assert f'<body class="bozulma-{bozulma}">' in yanit.get_data(as_text=True)


def test_gorsel_kirik_adresi_bozar(istemci):
    metin = istemci.get("/urun/1?bozulma=gorsel_kirik").get_data(as_text=True)
    assert "/static/img/yok-kapak1.svg" in metin


def test_bilinmeyen_bozulma_400(istemci):
    assert istemci.get("/?bozulma=olmayan").status_code == 400


def test_etiketler_dosyasi():
    with open(ETIKETLER, encoding="utf-8") as f:
        satirlar = list(csv.DictReader(f))
    assert len(satirlar) == 64
    etiketler = [s["etiket"] for s in satirlar]
    assert etiketler.count("hata") == 32
    assert etiketler.count("kozmetik") == 32
    for s in satirlar:
        assert BOZULMALAR[s["bozulma"]] == s["etiket"]
        assert s["gerekce"]
