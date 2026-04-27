# backend/app/utils/scoring.py
import logging

logger = logging.getLogger(__name__)


def calculate_overall_score(emotion, speech, sentiment, resume_match):
    """
    Returns overall score between 0.0 – 1.0
    """

    try:
        # --- Emotion Score ---
        # Consider both positive and negative signals
        happy = emotion.get("happy", 0)
        neutral = emotion.get("neutral", 0)
        stress = emotion.get("stress", 0)

        emotion_score = (happy * 0.6 + neutral * 0.3) - (stress * 0.2)
        emotion_score = max(0, min(emotion_score, 1))


        # --- Speech Score ---
        speech_rate = speech.get("speech_rate", 120)

        # Ideal range: 110–140 WPM
        if 110 <= speech_rate <= 140:
            speech_score = 1.0
        else:
            deviation = abs(speech_rate - 125)
            speech_score = max(0, 1 - (deviation / 100))


        # --- Sentiment Score ---
        sentiment_score = sentiment.get("score", 0.5)
        sentiment_score = max(0, min(sentiment_score, 1))


        # --- Resume Match ---
        resume_score = resume_match.get("similarity_score", 0) / 100
        resume_score = max(0, min(resume_score, 1))


        # --- Weights (configurable) ---
        weights = {
            "emotion": 0.25,
            "speech": 0.25,
            "sentiment": 0.25,
            "resume": 0.25
        }

        overall = (
            emotion_score * weights["emotion"] +
            speech_score * weights["speech"] +
            sentiment_score * weights["sentiment"] +
            resume_score * weights["resume"]
        )

        return round(overall, 3)

    except Exception as e:
        logger.error(f"Error calculating score: {e}")
        return 0.0