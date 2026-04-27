export default function ReportCard({ report }) {
  return (
    <div className="report-card">
      <div>
        <strong>{report.candidate_name}</strong> — {report.job_title}
      </div>

      <div>Emotion: {report.emotion}</div>
      <div>Speech Rate: {report.speech_rate} wpm</div>
      <div>Sentiment: {report.sentiment}</div>
      <div>Resume Match: {report.resume_match}%</div>

      <div className="score">
        <strong>Overall Score:</strong> {report.overall_score}%
      </div>

      <div
        className={`recommendation ${
          report.recommendation === "Strong Fit"
            ? "strong"
            : "review"
        }`}
      >
        <strong>Recommendation:</strong> {report.recommendation}
      </div>
    </div>
  );
}