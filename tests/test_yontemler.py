"""Dört yöntem, değişen bölge ve fark kutuları için testler (yapay görüntülerle)."""

import numpy as np
import pytest

from arac import ayarlar, yontemler


def modeller_yuklu():
    from transformers import AutoConfig

    try:  # Ağırlıkları yüklemeden yalnızca önbellekte olup olmadıklarına bakılır.
        AutoConfig.from_pretrained(ayarlar.CLIP_MODELI, local_files_only=True)
        AutoConfig.from_pretrained(ayarlar.DINO_MODELI, local_files_only=True)
        return True
    except OSError:
        return False


modeller_gerekli = pytest.mark.skipif(not modeller_yuklu(), reason="CLIP/DINOv2 modelleri yüklü değil")


@pytest.fixture
def temiz():
    goruntu = np.full((300, 400, 3), 250, dtype=np.uint8)
    goruntu[40:80, 40:360] = (47, 93, 70)  # menü benzeri bir şerit
    return goruntu


@pytest.fixture
def boyali(temiz):
    goruntu = temiz.copy()
    goruntu[150:180, 200:240] = (200, 30, 30)  # 40x30 piksellik kare
    return goruntu


def test_ayni_goruntude_skorlar_sifir(temiz):
    kopya = temiz.copy()
    assert yontemler.piksel_farki(temiz, kopya) == 0
    assert yontemler.ssim_farki(temiz, kopya) == pytest.approx(0, abs=1e-9)
    assert yontemler.clip_mesafesi(temiz, kopya) == 0
    assert yontemler.dino_mesafesi(temiz, kopya) == 0
    assert yontemler.degisen_bolge(temiz, kopya) is None


def test_boyanan_kare_piksel_ve_ssim(temiz, boyali):
    assert yontemler.piksel_farki(temiz, boyali) == pytest.approx(40 * 30 / (400 * 300))
    assert yontemler.ssim_farki(temiz, boyali) > 0


def test_degisen_bolge_kareyi_kapsar(temiz, boyali):
    x0, y0, x1, y1 = yontemler.degisen_bolge(temiz, boyali)
    assert x0 <= 200 and y0 <= 150 and x1 >= 240 and y1 >= 180
    assert x1 - x0 >= 224 and y1 - y0 >= 224
    assert x0 >= 0 and y0 >= 0 and x1 <= 400 and y1 <= 300


def test_fark_kutulari_kutu_cizer(temiz, boyali):
    cizim, kutular = yontemler.fark_kutulari(temiz, boyali)
    assert len(kutular) >= 1
    assert cizim.shape == boyali.shape
    assert not np.array_equal(cizim, boyali)


@modeller_gerekli
def test_embedding_mesafeleri_pozitif(temiz, boyali):
    assert yontemler.clip_mesafesi(temiz, boyali) > 0
    assert yontemler.dino_mesafesi(temiz, boyali) > 0
    assert yontemler.clip_mesafesi(temiz, boyali, kesit=False) > 0
    assert yontemler.dino_mesafesi(temiz, boyali, kesit=False) > 0
