import React, { useEffect, useState } from "react";
import axiosInstance from "../../api/axiosInstance";
import VideoRecorder from "../../components/video/VideoRecorder";
import AnalysisResult from "../../components/analysis/AnalysisResult";
import "../../css/PracticeInterview.css";

export default function PracticeInterview() {
  const [questions, setQuestions] = useState([]);
  const [index, setIndex] = useState(0);
  const [analysis, setAnalysis] = useState(null);
  const [videoBlob, setVideoBlob] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadQuestions();
  }, []);

  const loadQuestions = async () => {
    try {
      const res = await axiosInstance.get("/practice/questions");
      setQuestions(res.data || []);
    } catch (err) {
      console.error("Failed to load practice questions", err);
    }
  };

  const handleSubmit = async () => {
    if (!videoBlob) {
      alert("Please record your answer first");
      return;
    }

    const formData = new FormData();
    formData.append("video", videoBlob);

    setLoading(true);
    try {
      const res = await axiosInstance.post(
        "/practice/analyze",
        formData,
        { headers: { "Content-Type": "multipart/form-data" } }
      );
      setAnalysis(res.data);
    } catch (err) {
      console.error("Practice analysis failed", err);
      alert("Analysis failed");
    } finally {
      setLoading(false);
    }
  };

  const nextQuestion = () => {
    setAnalysis(null);
    setVideoBlob(null);
    setIndex((prev) => prev + 1);
  };

  if (questions.length === 0) {
    return <p className="muted">No practice questions available.</p>;
  }

  if (index >= questions.length) {
    return <p className="muted">Practice completed 🎉</p>;
  }

  return (
    <div className="practice-box">
      <h3 className="practice-question">
        {questions[index].text}
      </h3>

      {!analysis && (
        <>
          <VideoRecorder
            mode="practice"
            onRecorded={setVideoBlob}
          />
          <button
            className="btn primary"
            onClick={handleSubmit}
            disabled={loading}
          >
            {loading ? "Analyzing..." : "Submit Answer"}
          </button>
        </>
      )}

      {analysis && (
        <>
          <AnalysisResult data={analysis} />
          <button className="btn secondary" onClick={nextQuestion}>
            Next Question
          </button>
        </>
      )}
    </div>
  );
}
