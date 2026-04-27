// src/components/AnalysisCard.jsx
import React from "react";
import "../../css/AnalysisCard.css";

export default function AnalysisCard({ data }) {
  if (!data) return null;

  return (
    <div className="analysis-card">
      <div className="analysis-header">
        <h4>Interview Analysis</h4>
        <span className="analysis-date">
          {new Date(data.createdAt).toLocaleString()}
        </span>
      </div>

      <div className="analysis-metrics">
        <div className="metric">
          <span className="metric-label">Emotion</span>
          <span className="metric-value">{data.emotion_score}</span>
        </div>

        <div className="metric">
          <span className="metric-label">Speech</span>
          <span className="metric-value">{data.speech_score}</span>
        </div>

        <div className="metric">
          <span className="metric-label">Sentiment</span>
          <span className="metric-value">{data.sentiment_score}</span>
        </div>
      </div>

      <div className="analysis-keywords">
        <h5>Matched Keywords</h5>
        {data.matched_keywords?.length ? (
          <div className="keyword-list">
            {data.matched_keywords.map((k, i) => (
              <span key={i} className="keyword-chip">
                {k}
              </span>
            ))}
          </div>
        ) : (
          <p className="muted">No significant keywords detected</p>
        )}
      </div>
    </div>
  );
}
