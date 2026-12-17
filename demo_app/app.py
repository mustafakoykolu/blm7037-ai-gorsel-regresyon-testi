"""MiniMarket: görsel regresyon testi için küçük demo mağaza."""

import json
from pathlib import Path

from flask import Blueprint, Flask, abort, current_app, redirect, render_template, request, url_for

from demo_app.scenarios import SCENARIOS, css_classes, parse_scenarios

PRODUCTS = json.loads((Path(__file__).parent / "products.json").read_text(encoding="utf-8"))
DEMO_EMAIL = "demo@minimarket.test"
DEMO_PASSWORD = "minimarket"

shop = Blueprint("shop", __name__)


def format_price(value):
    whole, cents = f"{value:.2f}".split(".")
    return f"{int(whole):,}".replace(",", ".") + f",{cents} ₺"


def active_scenarios():
    return current_app.config["ACTIVE_SCENARIOS"]


@shop.before_app_request
def select_scenarios_from_url():
    # Seçim sunucuda tutulur: tarayıcıdan açılan senaryo Selenium oturumunda da görünür.
    if "scenarios" in request.args:
        current_app.config["ACTIVE_SCENARIOS"] = set(parse_scenarios(request.args["scenarios"]))


@shop.app_context_processor
def inject_scenarios():
    return {"scenario_classes": css_classes(active_scenarios())}


@shop.route("/")
def index():
    featured = [p for p in PRODUCTS if p["featured"]]
    return render_template("index.html", page="home", featured=featured, order_count=1248)


@shop.route("/products")
def product_list():
    category = request.args.get("category", "")
    shown = [p for p in PRODUCTS if not category or p["category"] == category]
    categories = sorted({p["category"] for p in PRODUCTS})
    return render_template("products.html", page="products", products=shown, categories=categories, category=category)


@shop.route("/products/<int:product_id>")
def product_detail(product_id):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if product is None:
        abort(404)
    return render_template("detail.html", page="detail", product=product)


@shop.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        if request.form.get("email") == DEMO_EMAIL and request.form.get("password") == DEMO_PASSWORD:
            return redirect(url_for("shop.index"))
        error = "E-posta veya şifre hatalı."
    return render_template("login.html", page="login", error=error)


@shop.route("/admin/scenarios", methods=["GET", "POST"])
def admin_scenarios():
    if request.method == "POST":
        chosen = [name for name in request.form.getlist("scenario") if name in SCENARIOS]
        current_app.config["ACTIVE_SCENARIOS"] = set(chosen)
        return redirect(url_for("shop.admin_scenarios"))
    return render_template("admin.html", page="admin", scenarios=SCENARIOS, active=active_scenarios())


def create_app():
    app = Flask(__name__)
    app.config["ACTIVE_SCENARIOS"] = set()
    app.jinja_env.filters["price"] = format_price
    app.register_blueprint(shop)
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
