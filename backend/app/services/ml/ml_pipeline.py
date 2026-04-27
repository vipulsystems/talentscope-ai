# backend/app/services/ml/ml_pipeline.py
import os
import subprocess
import uuid
import tempfile
import logging

from .emotion import analyze_emotion
from .prosody import analyze_speech
from .stt import transcribe_audio
from .sentiment import analyze_text
from app.models.resume_match import match_resume_to_jd
from app.utils.scoring import calculate_overall_score

logger = logging.getLogger(__name__)


def analyze_interview(video_path, resume_text="", jd_requirements=None):
    """
    End-to-end ML pipeline for interview analysis
    """

    jd_requirements = jd_requirements or []

    # ---------- 1. Emotion ----------
    emotion_result = analyze_emotion(video_path)

    # ---------- 2. Extract Audio ----------
    audio_path = None

    try:
        temp_dir = tempfile.gettempdir()
        audio_path = os.path.join(temp_dir, f"{uuid.uuid4().hex}.wav")

        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                video_path,
                "-ar", "16000",
                "-ac", "1",
                audio_path
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True
        )

    except Exception as e:
        logger.error(f"Audio extraction failed: {e}")
        audio_path = None

    # ---------- 3. Speech ----------
    speech_result = {}
    if audio_path and os.path.exists(audio_path):
        speech_result = analyze_speech(audio_path)

    # ---------- 4. STT + Sentiment ----------
    transcribed_text = ""
    sentiment_result = {}

    if audio_path and os.path.exists(audio_path):
        transcribed_text = transcribe_audio(audio_path)
        sentiment_result = analyze_text(transcribed_text)

    # ---------- 5. Resume Matching ----------
    resume_match = match_resume_to_jd(resume_text, jd_requirements)

    # ---------- 6. Final Scoring ----------
    overall_score = calculate_overall_score(
        emotion_result,
        speech_result,
        sentiment_result,
        resume_match
    )

    # ---------- Cleanup ----------
    if audio_path and os.path.exists(audio_path):
        try:
            os.remove(audio_path)
        except Exception as e:
            logger.warning(f"Failed to delete temp audio: {e}")

    # ---------- Final Output ----------
    return {
        "scores": {
            "overall": overall_score,
            "emotion": emotion_result,
            "speech": speech_result,
            "sentiment": sentiment_result,
            "resume": resume_match
        },
        "transcript": transcribed_text
    }