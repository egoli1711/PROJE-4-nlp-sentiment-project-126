import os
from urllib.parse import urlparse

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


def get_setting(name: str, default: str = "") -> str:
    try:
        value = st.secrets.get(name)
    except StreamlitSecretNotFoundError:
        value = None
    if value is None or not str(value).strip():
        value = os.getenv(name, default)
    return str(value).strip()


def is_secure_api_url(api_url: str) -> bool:
    parsed = urlparse(api_url)
    if parsed.scheme == "https" and parsed.netloc:
        return True
    return parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1"}
