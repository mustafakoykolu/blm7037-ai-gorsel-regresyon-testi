"""Selenium ile her sayfanın 3 çekiminin birebir aynı olduğunu test eder."""

import pytest
from selenium.common.exceptions import WebDriverException
from urllib3.exceptions import MaxRetryError

from arac import yakala


@pytest.fixture(scope="module")
def surucu():
    try:
        s = yakala.surucu_ac()
    except (
        WebDriverException,
        MaxRetryError,
    ) as hata:  # Selenium yoksa test atlanır; yanlış pencere boyutu ise hata verir.
        pytest.skip(f"Selenium kullanılamıyor: {hata}")
    try:
        yakala.ekran_al(s, "anasayfa")
    except WebDriverException as hata:
        s.quit()
        pytest.skip(f"Mağaza kullanılamıyor: {hata}")
    yield s
    s.quit()


@pytest.mark.selenium
def test_uc_cekim_ayni(surucu):
    assert yakala.gurultu_kontrolu(surucu) == 0
