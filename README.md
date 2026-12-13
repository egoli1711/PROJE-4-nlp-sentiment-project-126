# AI Destekli Müşteri Yorum Analizi

DistilBERT ile müşteri yorumlarını pozitif veya negatif olarak sınıflandıran FastAPI ve Streamlit prototipi.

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

Python 3.10 veya üzeri gerekir. İki terminal açın:

1. Sanal ortam oluşturup bağımlılıkları yükleyin:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r backend/requirements.txt
   pip install -r frontend/requirements.txt
   ```

2. `.env.example` dosyasını `.env` olarak kopyalayın. İçindeki `API_KEY` değerini güçlü bir anahtarla değiştirin:

   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

   `.env` dosyası yerel çalıştırmada otomatik yüklenir. Dağıtım ortamında aynı değerleri gizli ortam değişkenleri olarak tanımlayın. API'yi başlatın:

   ```powershell
   uvicorn backend.app:app --host 0.0.0.0 --port 8000
   ```

   İlk API analizi, fine-tuned modeli Hugging Face'den indirir. Başarılı başlatma için internet erişimi ve yeterli disk/bellek gerekir.

3. Diğer terminalde Streamlit'i başlatın. `API_URL` ve `API_KEY`, backend ile aynı adres ve anahtarı kullanmalıdır:

   ```powershell
   streamlit run streamlit_app.py
   ```

## API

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

Streamlit Community Cloud arayüzü çalıştırır; FastAPI API'si ayrı bir sunucuya dağıtılmalıdır. API'yi dağıtmadan paylaşım bağlantısı çalışmaz.

1. Depoyu GitHub'a gönderin.
2. FastAPI'yi HTTPS destekleyen bir Python sunucusuna dağıtın. Sunucu kök dizin olarak `backend` klasörünü kullanıyorsa bağımlılık kurulum komutu `pip install -r requirements.txt`, başlatma komutu:

   ```text
   uvicorn app:app --host 0.0.0.0 --port $PORT
   ```

   Sunucu kökü depo ana diziniyse `pip install -r backend/requirements.txt` ve `uvicorn backend.app:app --host 0.0.0.0 --port $PORT` kullanın. Backend sunucusunun gizli ortam değişkenlerine güçlü bir `API_KEY` ve isteğe bağlı `MODEL_NAME` ekleyin. API `/health` adresi dışarıdan HTTPS ile erişilebilir olmalıdır.
3. Streamlit Community Cloud'da GitHub deposunu seçin ve ana dosya olarak `streamlit_app.py` belirtin. Kök `requirements.txt` arayüz bağımlılıklarını kurar.
4. Streamlit uygulamasının **Settings → Secrets** bölümüne aşağıdaki TOML değerlerini ekleyin. `API_URL`, backend'in kök HTTPS adresi olmalı (`/analyze` eklemeyin); `API_KEY` backend'de ayarladığınız anahtarla aynı olmalıdır:

   ```toml
   API_URL = "https://your-public-api.example.com"
   API_KEY = "uzun-ve-rastgele-gizli-anahtar"
   ```

   `.streamlit/secrets.toml.example` örnektir; gerçek anahtarı GitHub'a yüklemeyin. Gerçek sırlar Streamlit Secrets ve backend ortam değişkenlerinde tutulmalıdır.
