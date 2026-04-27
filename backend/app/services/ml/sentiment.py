# backend/app/services/ml/sentiment.py
import logging
from transformers import pipeline

logger = logging.getLogger(__name__)

# Load once (can be moved to app startup later)
sentiment_analyzer = pipeline("sentiment-analysis")


def analyze_text(text: str):
    """
    Analyze sentiment from text.
    Returns:
      {
        "label": "positive" | "negative",
        "score": float (0–1 normalized)
      }
    """

    if not text or not text.strip():
        return {
            "label": "neutral",
            "score": 0.5
        }

    try:
        result = sentiment_analyzer(text[:512])[0]

        label = result["label"].lower()
        confidence = float(result["score"])  # already 0–1

        # Normalize score meaning:
        # positive → high score
        # negative → low score
        if label == "positive":
            score = confidence
        else:
            score = 1 - confidence

        return {
            "label": label,
            "score": round(score, 3)
        }

    except Exception as e:
        logger.error(f"Sentiment analysis failed: {e}")

        return {
            "label": "neutral",
            "score": 0.5
        }