import React from "react";
import "../../css/AnalysisResult.css";

export default function AnalysisResult({ data }) {
  if (!data) return null;

  const {
    emotion,
    speech,
    sentiment,
    resume_match,
    overall_score,
    recommendation,
  } = data;

  return (
    <div className="analysis-card">
      <h3 className="analysis-title">Interview Performance Analysis</h3>

      <div className="analysis-grid">
        <Metric label="Dominant Emotion" value={emotion?.dominant_emotion} />
        <Metric
          label="Speech Rate"
          value={`${speech?.speech_rate || 0} wpm`}
        />
        <Metric label="Sentiment" value={sentiment?.sentiment} />
        <Metric
          label="Resume Match"
          value={`${Math.round(
            (resume_match?.similarity_score || 0) * 100
          )}%`}
        />
      </div>

      <div className="analysis-summary">
        <div className="score">
          Overall Score:{" "}
          <span>{overall_score ? `${overall_score}%` : "—"}</span>
        </div>

        <div
          className={`recommendation ${recommendation
            ?.toLowerCase()
            .replace(" ", "-")}`}
        >
          {recommendation}
        </div>
      </div>
    </div>
  );
}

function Metric({ label, value }) {
  return (
    <div className="metric">
      <span className="metric-label">{label}</span>
      <span className="metric-value">{value || "—"}</span>
    </div>
  );
}
