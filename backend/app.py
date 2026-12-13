import logging
import os
import secrets
from functools import lru_cache
from typing import Annotated, Any

from fastapi import Depends, FastAPI, Header, HTTPException, status
from dotenv import load_dotenv
from pydantic import BaseModel, Field, field_validator
from transformers import pipeline

load_dotenv()

logger = logging.getLogger(__name__)
MODEL_NAME = os.getenv(
    "MODEL_NAME",
    "distilbert/distilbert-base-uncased-finetuned-sst-2-english",
)

app = FastAPI(
    title="Customer Review Sentiment API",
    description="Sentiment analysis for customer feedback using fine-tuned DistilBERT.",
    version="1.0.0",
)


class AnalysisRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Text must contain at least one non-whitespace character.")
        return value


class AnalysisResponse(BaseModel):
    sentiment: str
    confidence: float
    positive_score: float
    negative_score: float


@lru_cache(maxsize=1)
def get_classifier() -> Any:
    return pipeline(
        "sentiment-analysis",
        model=MODEL_NAME,
        tokenizer=MODEL_NAME,
        framework="pt",
    )


def require_api_key(
    supplied_key: Annotated[str | None, Header(alias="X-API-Key")] = None,
) -> None:
    expected_key = os.getenv("API_KEY")
    if not expected_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="API key is not configured on the server.",
        )
    if supplied_key is None or not secrets.compare_digest(supplied_key, expected_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key.",
        )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/analyze",
    response_model=AnalysisResponse,
    dependencies=[Depends(require_api_key)],
)
def analyze(request: AnalysisRequest) -> AnalysisResponse:
    try:
        predictions = get_classifier()(request.text, truncation=True, top_k=None)
    except Exception as exc:
        logger.exception("Sentiment model inference failed.")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The sentiment model is currently unavailable.",
        ) from exc

    if predictions and isinstance(predictions[0], list):
        predictions = predictions[0]
    scores = {
        item["label"].upper(): float(item["score"])
        for item in predictions
        if item.get("label", "").upper() in {"POSITIVE", "NEGATIVE"}
    }
    if set(scores) != {"POSITIVE", "NEGATIVE"}:
        logger.error("Unexpected sentiment model output labels.")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The sentiment model returned an unsupported result.",
        )

    sentiment = "positive" if scores["POSITIVE"] >= scores["NEGATIVE"] else "negative"
    return AnalysisResponse(
        sentiment=sentiment,
        confidence=max(scores.values()),
        positive_score=scores["POSITIVE"],
        negative_score=scores["NEGATIVE"],
    )
