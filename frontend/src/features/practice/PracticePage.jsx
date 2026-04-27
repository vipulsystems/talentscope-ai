// frontend/src/pages/PracticePage.jsx
import { useEffect, useState } from "react";
import axiosInstance from "../../api/axiosInstance";
import VideoRecorderPractice from "../components/VideoRecorderPractice";
import AnalysisResult from "../components/AnalysisResult";

import "../css/PracticePage.css";

export default function PracticePage() {
  const [questions, setQuestions] = useState([]);
  const [lastResult, setLastResult] = useState(null);
  const candidate = JSON.parse(localStorage.getItem("user")) || { _id: "anon" };

  useEffect(() => {
    async function load() {
      try {
        const res = await axiosInstance.get("/practice/questions");
        setQuestions(res.data || []);
      } catch (err) {
        console.error(err);
      }
    }
    load();
  }, []);

  return (
    <div className="practice-page">
      <section className="practice-header">
        <h2>Practice Mode</h2>
        <p>
          Practice answering common interview questions. Record your response
          and receive AI-based feedback to improve.
        </p>
      </section>

      <section className="practice-section">
        <h3>Practice Questions</h3>

        <ol className="question-list">
          {questions.map((q) => (
            <li key={q.id}>{q.text}</li>
          ))}
        </ol>
      </section>

      <section className="practice-section">
        <h3>Record & Analyze</h3>

        <div className="practice-recorder">
          <VideoRecorderPractice
            candidateId={candidate._id}
            onResult={(r) => setLastResult(r)}
          />
        </div>
      </section>

      {lastResult && (
        <section className="practice-section">
          <h3>Last Practice Analysis</h3>
          <AnalysisResult data={lastResult} />
        </section>
      )}
    </div>
  );
}
