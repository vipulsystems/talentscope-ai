import React from "react";

export default function PracticeQuestionCard({ question }) {
  return (
    <div className="question-card">
      <h3>Interview Question</h3>
      <p>{question.text}</p>
    </div>
  );
}
