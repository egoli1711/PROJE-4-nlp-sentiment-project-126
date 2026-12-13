# AI Destekli Müşteri Yorum Analizi

DistilBERT ile müşteri yorumlarını pozitif veya negatif olarak sınıflandıran Streamlit uygulaması. Model, Streamlit uygulamasının içinde çalışır; paylaşmak için ayrıca API URL'si veya API anahtarı gerekmez. İsteğe bağlı FastAPI servisi de projede bulunur.

## Proje yapısı

```text
backend/
  app.py
  requirements.txt
frontend/
  app.py
  requirements.txt
tests/
  test_api.py
.env.example
requirements.txt
streamlit_app.py
```

## Yerel çalıştırma

Python 3.10 veya üzeri gerekir. Streamlit uygulamasını başlatmak için:

1. Sanal ortam oluşturup Streamlit ve model bağımlılıklarını yükleyin:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r frontend/requirements.txt
   ```

2. Arayüzü başlatın:

   ```powershell
   streamlit run streamlit_app.py
   ```

   İlk yorum analizinde model Hugging Face'den indirilir. İlk çalıştırma internet erişimi ve modelin indirilip belleğe yüklenmesi için zaman gerektirir. Model adını değiştirmek isterseniz isteğe bağlı `.env` dosyasına `MODEL_NAME=...` ekleyin.

## İsteğe bağlı FastAPI

FastAPI servisini ayrıca kullanmak için backend bağımlılıklarını kurun, `API_KEY` ortam değişkenini güçlü bir değerle ayarlayın ve aşağıdaki komutla başlatın:

```powershell
pip install -r backend/requirements.txt
uvicorn backend.app:app --host 0.0.0.0 --port 8000
```

- `GET /health` — anahtarsız servis sağlık kontrolü.
- `POST /analyze` — `X-API-Key` başlığı gerekir. Gövde: `{"text":"Ürün çok iyi"}`.
- Metin 1–5000 karakter olmalıdır. Yanıt; `sentiment`, `confidence`, `positive_score` ve `negative_score` alanlarını içerir.
- Swagger arayüzü: `http://localhost:8000/docs`.

## Test

```powershell
pip install httpx pytest
pytest -q
```

Testler modeli indirmeden API anahtarı kontrolünü, doğrulamayı ve tahmin yanıtını denetler.

## Streamlit Community Cloud yayını

1. Depoyu GitHub'a gönderin.
2. Streamlit Community Cloud'da GitHub deposunu seçip ana dosya olarak `streamlit_app.py` belirtin. Kök `requirements.txt`, Streamlit ile DistilBERT/PyTorch bağımlılıklarını yükler.
3. Secrets veya API yapılandırması eklemeniz gerekmez. İlk analizde model indirilip yüklenirken bekleyin; sonraki analizler önbelleğe alınmış modeli kullanır.
