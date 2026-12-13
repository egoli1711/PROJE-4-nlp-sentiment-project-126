import requests
import streamlit as st
from dotenv import load_dotenv

if __package__:
    from .config import get_setting, is_secure_api_url
else:
    from config import get_setting, is_secure_api_url

load_dotenv()

st.set_page_config(page_title="Müşteri Yorum Analizi", page_icon="💬")

st.title("Müşteri Yorum Analizi")
st.write("Yorumun duygu durumunu DistilBERT ile anında analiz edin.")

api_url = get_setting("API_URL").rstrip("/")
api_key = get_setting("API_KEY")

if not api_url or not api_key:
    st.error(
        "Uygulama henüz yapılandırılmadı. Streamlit Secrets bölümüne API_URL ve "
        "API_KEY ekleyin. Yerel kullanımda .env dosyasını doldurun."
    )
    st.stop()
if not is_secure_api_url(api_url):
    st.error("API_URL HTTPS kullanmalı. Yerel geliştirmede localhost adresleri kullanılabilir.")
    st.stop()

with st.form("sentiment_form"):
    review = st.text_area(
        "Müşteri yorumu",
        placeholder="Örn. Ürün hızlı teslim edildi ve kalitesi çok iyi.",
        max_chars=5000,
        height=160,
    )
    submitted = st.form_submit_button("Yorumu analiz et", type="primary")

if submitted:
    if not review.strip():
        st.warning("Lütfen analiz edilecek bir yorum girin.")
    elif not api_key:
        st.error("API anahtarı yapılandırılmamış. Uygulama yöneticinize başvurun.")
    else:
        try:
            response = requests.post(
                f"{api_url}/analyze",
                headers={"X-API-Key": api_key},
                json={"text": review},
                timeout=60,
            )
            response.raise_for_status()
            result = response.json()
        except requests.Timeout:
            st.error("API yanıt vermedi. Lütfen biraz sonra tekrar deneyin.")
        except requests.HTTPError as exc:
            if exc.response is not None and exc.response.status_code == 401:
                st.error("API anahtarı geçersiz. Uygulama yöneticinize başvurun.")
            else:
                st.error("Analiz tamamlanamadı. API durumunu kontrol edip tekrar deneyin.")
        except requests.RequestException:
            st.error("API'ye bağlanılamadı. API adresini ve sunucu durumunu kontrol edin.")
        else:
            label = "Pozitif" if result["sentiment"] == "positive" else "Negatif"
            color = "green" if result["sentiment"] == "positive" else "red"
            st.markdown(f"### Duygu: :{color}[{label}]")
            st.metric("Güven", f"{result['confidence']:.1%}")
            st.caption(
                "Pozitif: "
                f"{result['positive_score']:.1%} · Negatif: "
                f"{result['negative_score']:.1%}"
            )
