"""MiniMarket duman (smoke) testleri ve senaryoların doğru CSS sınıfını eklemesi."""

import pytest

from demo_app.app import create_app, format_price
from demo_app.scenarios import SCENARIOS, css_classes, parse_scenarios


@pytest.fixture
def client():
    app = create_app()
    app.testing = True
    return app.test_client()


@pytest.mark.parametrize(
    ("url", "page_class"),
    [("/", "page-home"), ("/products", "page-products"), ("/products/1", "page-detail"), ("/login", "page-login")],
)
def test_pages_load(client, url, page_class):
    response = client.get(url)
    assert response.status_code == 200
    assert page_class in response.get_data(as_text=True)


def test_home_has_dynamic_elements_and_masked_clock(client):
    html = client.get("/").get_data(as_text=True)
    assert 'id="footer-clock"' in html and 'id="order-count"' in html


def test_products_has_eight_cards_and_filter(client):
    assert client.get("/products").get_data(as_text=True).count("product-link") == 8
    assert client.get("/products?category=Ev").get_data(as_text=True).count("product-link") == 4


def test_detail_has_add_to_cart_button(client):
    assert 'id="add-to-cart"' in client.get("/products/2").get_data(as_text=True)


def test_unknown_product_is_404(client):
    assert client.get("/products/999").status_code == 404


def test_wrong_login_shows_error(client):
    html = client.post("/login", data={"email": "a@b.c", "password": "x"}).get_data(as_text=True)
    assert "E-posta veya şifre hatalı." in html


def test_correct_login_redirects_home(client):
    response = client.post("/login", data={"email": "demo@minimarket.test", "password": "minimarket"})
    assert response.status_code == 302


@pytest.mark.parametrize("name", sorted(SCENARIOS))
def test_each_scenario_adds_its_css_class(client, name):
    html = client.get(f"/?scenarios={name}").get_data(as_text=True)
    assert f"sc-{name}" in html


def test_scenario_selection_is_kept_on_server(client):
    client.get("/?scenarios=overlap,new_theme")
    html = client.get("/products").get_data(as_text=True)
    assert "sc-new_theme" in html and "sc-overlap" in html
    client.get("/?scenarios=")
    assert "sc-overlap" not in client.get("/").get_data(as_text=True)


def test_admin_page_toggles_scenarios(client):
    client.post("/admin/scenarios", data={"scenario": ["missing_button", "bilinmeyen"]})
    html = client.get("/admin/scenarios").get_data(as_text=True)
    assert 'value="missing_button" checked' in html
    assert "sc-missing_button" in html


def test_parse_scenarios_ignores_unknown_names():
    assert parse_scenarios("overlap, yok ,new_theme") == ["overlap", "new_theme"]
    assert parse_scenarios(None) == []
    assert css_classes({"b_x", "a_y"}) == "sc-a_y sc-b_x"


def test_price_format():
    assert format_price(1249.5) == "1.249,50 ₺"
    assert format_price(89.9) == "89,90 ₺"
