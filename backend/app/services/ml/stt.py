# backend/app/services/ml/stt.py
import speech_recognition as sr
import logging

logger = logging.getLogger(__name__)

recognizer = sr.Recognizer()


def transcribe_audio(audio_path: str) -> str:
    """
    Convert speech to text using chunk-based processing.
    """

    try:
        with sr.AudioFile(audio_path) as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)

            full_text = []

            while True:
                try:
                    # Read in chunks (~30 sec)
                    audio_chunk = recognizer.record(source, duration=30)

                    if not audio_chunk.frame_data:
                        break

                    text = recognizer.recognize_google(audio_chunk)
                    full_text.append(text)

                except sr.UnknownValueError:
                    # skip unclear chunk
                    continue

                except sr.RequestError as e:
                    logger.error(f"STT API error: {e}")
                    break

            return " ".join(full_text)

    except Exception as e:
        logger.error(f"STT failed: {e}")
        return ""