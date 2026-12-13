import logging
import os
from typing import Any

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)
MODEL_NAME = os.getenv(
    "MODEL_NAME",
    "distilbert/distilbert-base-uncased-finetuned-sst-2-english",
)

st.set_page_config(page_title="Müşteri Yorum Analizi", page_icon="💬")

st.title("Müşteri Yorum Analizi")
st.write("Yorumun duygu durumunu DistilBERT ile anında analiz edin.")
st.caption("İlk analiz sırasında DistilBERT modeli indirilip yüklenir; bu işlem biraz sürebilir.")


@st.cache_resource(show_spinner="DistilBERT modeli indiriliyor ve yükleniyor...")
def get_classifier() -> Any:
    from transformers import pipeline

    return pipeline(
        "sentiment-analysis",
        model=MODEL_NAME,
        tokenizer=MODEL_NAME,
        framework="pt",
        device=-1,
    )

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
    else:
        try:
            predictions = get_classifier()(review.strip(), truncation=True, top_k=None)
        except (OSError, RuntimeError, ValueError):
            logger.exception("DistilBERT sentiment analysis failed.")
            st.error(
                "Model yüklenemedi veya analiz tamamlanamadı. Biraz sonra tekrar deneyin; "
                "sorun sürerse uygulama loglarını kontrol edin."
            )
        else:
            if predictions and isinstance(predictions[0], list):
                predictions = predictions[0]
            scores = {
                item["label"].upper(): float(item["score"])
                for item in predictions
                if item.get("label", "").upper() in {"POSITIVE", "NEGATIVE"}
            }
            if set(scores) != {"POSITIVE", "NEGATIVE"}:
                st.error("Model beklenmeyen bir sonuç döndürdü.")
            else:
                sentiment = (
                    "positive" if scores["POSITIVE"] >= scores["NEGATIVE"] else "negative"
                )
                label = "Pozitif" if sentiment == "positive" else "Negatif"
                color = "green" if sentiment == "positive" else "red"
                st.markdown(f"### Duygu: :{color}[{label}]")
                st.metric("Güven", f"{max(scores.values()):.1%}")
                st.caption(
                    f"Pozitif: {scores['POSITIVE']:.1%} · "
                    f"Negatif: {scores['NEGATIVE']:.1%}"
                )
