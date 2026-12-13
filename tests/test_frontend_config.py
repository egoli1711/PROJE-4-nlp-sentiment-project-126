from types import SimpleNamespace
from unittest.mock import Mock

from streamlit.errors import StreamlitSecretNotFoundError

from frontend import config


def test_get_setting_falls_back_to_environment_without_secrets(monkeypatch) -> None:
    secrets = Mock()
    secrets.get.side_effect = StreamlitSecretNotFoundError("Secrets are not configured.")
    monkeypatch.setattr(config, "st", SimpleNamespace(secrets=secrets))
    monkeypatch.setenv("API_URL", "http://localhost:8000")

    assert config.get_setting("API_URL") == "http://localhost:8000"


def test_get_setting_prefers_streamlit_secret(monkeypatch) -> None:
    secrets = Mock()
    secrets.get.return_value = "https://api.example.com"
    monkeypatch.setattr(config, "st", SimpleNamespace(secrets=secrets))
    monkeypatch.setenv("API_URL", "http://localhost:8000")

    assert config.get_setting("API_URL") == "https://api.example.com"


def test_public_api_url_requires_https() -> None:
    assert config.is_secure_api_url("https://api.example.com")
    assert config.is_secure_api_url("http://localhost:8000")
    assert not config.is_secure_api_url("http://api.example.com")
