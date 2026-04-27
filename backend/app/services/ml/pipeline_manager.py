# backend/app/services/ml/pipeline_manager.py

# backend/app/services/ml/pipeline_manager.py

import logging
from .ml_pipeline import analyze_interview

logger = logging.getLogger(__name__)


class PipelineManager:
    """
    Orchestrates ML pipeline execution.
    Acts as abstraction layer between API and ML logic.
    """

    def __init__(self):
        pass

    def run_analysis(self, video_path, resume_text="", jd_requirements=None):
        """
        Main entry point for analysis.
        """

        try:
            result = analyze_interview(
                video_path=video_path,
                resume_text=resume_text,
                jd_requirements=jd_requirements
            )

            return {
                "status": "success",
                "data": result
            }

        except Exception as e:
            logger.error(f"Pipeline execution failed: {e}")

            return {
                "status": "error",
                "message": "Analysis failed",
                "data": None
            }