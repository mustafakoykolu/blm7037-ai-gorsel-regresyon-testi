"""Açılıp kapatılabilen görsel senaryolar.

Her senaryo <body> etiketine "sc-<ad>" sınıfını ekler; görünüm değişikliği
static/scenarios.css içindedir.
"""

SCENARIOS = {
    "missing_button": "Ürün detayında 'Sepete ekle' butonu kaybolur",
    "overlap": "Ana sayfada banner menünün üzerine biner",
    "price_contrast": "Ürün listesinde fiyatlar açık griye döner",
    "text_overflow": "Uzun ürün adı kartın dışına taşar",
    "misalign_20px": "Ürün listesinde bir kart 20 px kayar",
    "font_fallback": "Giriş sayfasında yazı tipi serif'e düşer",
    "dynamic_data": "Ana sayfada sipariş sayacı ve son güncelleme metni değişir",
    "render_shift_1px": "Ürün listesi içeriği 1 px kayar",
    "render_shift_2px": "Ürün listesi içeriği 2 px kayar",
    "new_theme": "Ana sayfa butonları maviden yeşile geçer",
    "promo_text": "Banner metni 'Kış indirimi' olur",
}


def parse_scenarios(text):
    """Virgülle ayrılmış listeden bilinen senaryo adlarını döndürür."""
    names = [part.strip() for part in (text or "").split(",")]
    return [name for name in names if name in SCENARIOS]


def css_classes(active):
    return " ".join(f"sc-{name}" for name in sorted(active))
