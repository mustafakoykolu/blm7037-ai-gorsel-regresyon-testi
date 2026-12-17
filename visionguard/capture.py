"""Selenium ile ekran görüntüsü alma: locator'lar, explicit wait ve maskeleme."""

import io
from contextlib import contextmanager

from PIL import Image, ImageDraw
from selenium import webdriver
from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from visionguard import config

NO_ANIMATION_CSS = (
    "*, *::before, *::after { animation: none !important; transition: none !important;"
    " caret-color: transparent !important; }"
)


class CaptureError(Exception):
    """Ortam sorunu (tarayıcı açılmadı, sayfa zamanında hazır olmadı); ürün kusuru değildir."""


def create_driver(headed=False):
    options = webdriver.ChromeOptions()
    if not headed:
        options.add_argument("--headless=new")
    options.add_argument(f"--window-size={config.WINDOW_WIDTH},{config.WINDOW_HEIGHT}")
    options.add_argument("--force-device-scale-factor=1")
    options.add_argument("--hide-scrollbars")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    try:
        if config.SELENIUM_URL:
            driver = webdriver.Remote(command_executor=config.SELENIUM_URL, options=options)
        else:
            driver = webdriver.Chrome(options=options)
    except WebDriverException as error:
        raise CaptureError(f"Tarayıcı başlatılamadı: {error.msg}") from error
    fit_viewport(driver)
    return driver


def fit_viewport(driver):
    """Pencereyi, sayfanın görünen alanı tam 1280x1024 olacak şekilde ayarlar."""
    inner_w, inner_h = driver.execute_script("return [window.innerWidth, window.innerHeight];")
    size = driver.get_window_size()
    driver.set_window_size(
        size["width"] + config.WINDOW_WIDTH - inner_w,
        size["height"] + config.WINDOW_HEIGHT - inner_h,
    )


@contextmanager
def browser(headed=False):
    driver = create_driver(headed)
    try:
        yield driver
    finally:
        driver.quit()


def wait_for(driver, condition, what):
    # FluentWait davranışı: yoklama sıklığı ve yok sayılan istisnalar açıkça verilir.
    wait = WebDriverWait(
        driver,
        config.WAIT_TIMEOUT,
        poll_frequency=0.25,
        ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
    )
    try:
        return wait.until(condition)
    except TimeoutException as error:
        raise CaptureError(
            f"{what} {config.WAIT_TIMEOUT} sn içinde gerçekleşmedi (ortam sorunu, ürün kusuru değil)"
        ) from error


def wait_ready(driver):
    wait_for(driver, EC.presence_of_element_located((By.ID, "page-ready")), "Sayfanın hazır olması")


def set_scenarios(driver, names):
    """Senaryoları açar ve uygulamanın tanımadığı adları döndürür."""
    driver.get(f"{config.APP_URL}/admin/scenarios?scenarios={','.join(names)}")
    wait_ready(driver)
    checked = driver.find_elements(By.CSS_SELECTOR, "input[name='scenario']:checked")
    active = {box.get_attribute("value") for box in checked}
    return [name for name in names if name not in active]


def click_menu(driver, link_text):
    driver.find_element(By.LINK_TEXT, link_text).click()
    wait_ready(driver)


def go_home(driver):
    driver.get(f"{config.APP_URL}/")
    wait_ready(driver)


def go_products(driver):
    go_home(driver)
    click_menu(driver, "Ürünler")


def go_detail(driver):
    go_products(driver)
    # XPath örneği: sayfa yapısı (sınıf adı, sıra) değişirse kırılır; bu yüzden
    # diğer yerlerde id, name, link metni veya CSS seçici tercih edildi.
    driver.find_element(By.XPATH, "(//a[contains(@class, 'product-link')])[1]").click()
    wait_ready(driver)


def go_login(driver):
    go_home(driver)
    click_menu(driver, "Giriş")
    driver.find_element(By.NAME, "email").send_keys("yanlis@ornek.com")
    driver.find_element(By.NAME, "password").send_keys("yanlis-sifre")
    driver.find_element(By.CSS_SELECTOR, "form button[type='submit']").click()
    wait_ready(driver)
    wait_for(
        driver, EC.text_to_be_present_in_element((By.ID, "login-error"), "hatalı"), "Giriş hata mesajının görünmesi"
    )


NAVIGATION = {
    "home": go_home,
    "products": go_products,
    "detail": go_detail,
    "login": go_login,
}


def mask_dynamic_areas(driver, image):
    """Bilinen dinamik alanları (saat gibi) gri kutuyla kapatır."""
    draw = ImageDraw.Draw(image)
    for selector in config.MASK_SELECTORS:
        for element in driver.find_elements(By.CSS_SELECTOR, selector):
            rect = element.rect
            draw.rectangle(
                [rect["x"] - 2, rect["y"] - 2, rect["x"] + rect["width"] + 2, rect["y"] + rect["height"] + 2],
                fill=config.MASK_COLOR,
            )
    return image


def capture_page(driver, page_name):
    """Sayfaya menüden gider, animasyonları kapatır ve maskeli görüntüyü döndürür."""
    NAVIGATION[page_name](driver)
    driver.execute_script(
        "var s = document.createElement('style'); s.textContent = arguments[0];"
        "document.head.appendChild(s); if (document.activeElement) document.activeElement.blur();",
        NO_ANIMATION_CSS,
    )
    image = Image.open(io.BytesIO(driver.get_screenshot_as_png())).convert("RGB")
    return mask_dynamic_areas(driver, image)
