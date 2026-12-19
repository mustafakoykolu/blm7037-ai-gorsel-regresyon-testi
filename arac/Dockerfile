# Test aracı: yakalama, değerlendirme ve sonuç sayfası (:8000). Model ağırlıkları imajın içindedir.
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONUTF8=1 HF_HOME=/opt/huggingface

# CUDA'lı büyük paketi indirmemek için CPU sürümü
RUN pip install --no-cache-dir torch==2.16.0 --index-url https://download.pytorch.org/whl/cpu
COPY requirements-arac.txt .
RUN pip install --no-cache-dir -r requirements-arac.txt

# Modeller kod değişince yeniden indirilmesin diye önce yalnızca gereken dosyalar kopyalanır.
COPY arac/__init__.py arac/ayarlar.py arac/modelleri_indir.py arac/
RUN python -m arac.modelleri_indir
ENV HF_HUB_OFFLINE=1

COPY pyproject.toml .
COPY arac/ arac/
COPY magaza/ magaza/
COPY tests/ tests/
EXPOSE 8000
CMD ["python", "-m", "arac.sonuc_sayfasi"]
