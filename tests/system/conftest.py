"""Sistem testleri çalışan uygulama ve gerçek tarayıcı gerektirir; yoksa atlanır."""

import urllib.request

import pytest

from visionguard import config
from visionguard.capture import CaptureError, browser, set_scenarios


def app_is_up():
    try:
        urllib.request.urlopen(f"{config.APP_URL}/", timeout=3)
        return True
    except OSError:
        return False


@pytest.fixture(scope="session")
def driver():
    if not app_is_up():
        pytest.skip(f"Uygulama çalışmıyor: {config.APP_URL}")
    try:
        with browser() as session:
            yield session
            set_scenarios(session, [])
    except CaptureError as error:
        pytest.skip(str(error))
