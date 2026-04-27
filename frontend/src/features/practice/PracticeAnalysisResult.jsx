import React from "react";

export default function PracticeAnalysisResult({ analysis }) {
  return (
    <div className="analysis-card">
      <h3>Performance Feedback</h3>

      <div className="analysis-grid">
        <Metric label="Emotion Score" value={analysis.emotion_score} />
        <Metric label="Speech Score" value={analysis.speech_score} />
        <Metric label="Sentiment Score" value={analysis.sentiment_score} />
        <Metric
          label="Resume Match"
          value={analysis.resume_match?.similarity_score}
        />
      </div>

      <p className="recommendation">
        {analysis.sentiment_score > 70
          ? "Good communication and confidence."
          : "Needs improvement in clarity and tone."}
      </p>
    </div>
  );
}

function Metric({ label, value }) {
  return (
    <div className="metric">
      <span>{label}</span>
      <strong>{value}%</strong>
    </div>
  );
}
