# backend/app/services/ml/emotion.py
import cv2
from deepface import DeepFace
import logging

logger = logging.getLogger(__name__)


def analyze_emotion(video_path):
    """
    Analyze emotion from video using frame sampling.
    Returns normalized emotion scores.
    """

    emotions = {
        "happy": 0,
        "neutral": 0,
        "sad": 0,
        "angry": 0,
        "surprise": 0,
        "fear": 0,
        "disgust": 0,
        "dominant_emotion": ""
    }

    cap = cv2.VideoCapture(video_path)

    frame_count = 0
    processed_frames = 0
    FRAME_SKIP = 15  # process every 15th frame (IMPORTANT)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1

        # Skip frames for performance
        if frame_count % FRAME_SKIP != 0:
            continue

        try:
            result = DeepFace.analyze(
                frame,
                actions=["emotion"],
                enforce_detection=False
            )

            emotion_data = result[0]["emotion"] if isinstance(result, list) else result["emotion"]

            # Accumulate ALL emotions (better than dominant only)
            for emotion in emotions:
                if emotion != "dominant_emotion":
                    emotions[emotion] += emotion_data.get(emotion, 0)

            processed_frames += 1

        except Exception as e:
            logger.warning(f"Emotion analysis failed for a frame: {e}")
            continue

    cap.release()

    # Normalize scores
    if processed_frames > 0:
        for k in emotions:
            if k != "dominant_emotion":
                emotions[k] /= processed_frames

        emotions["dominant_emotion"] = max(
            {k: v for k, v in emotions.items() if k != "dominant_emotion"},
            key=lambda x: emotions[x]
        )
    else:
        logger.warning("No frames processed for emotion analysis")
        emotions["dominant_emotion"] = "neutral"

    return emotions