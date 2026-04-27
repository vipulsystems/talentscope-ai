// src/components/JobApply.jsx
import { useState } from "react";
import axiosInstance from "../../api/axiosInstance";

export default function JobApply({ jobId, onApplied }) {
  const [resume, setResume] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!resume) {
      alert("Please select a resume file");
      return;
    }

    const formData = new FormData();
    formData.append("jobId", jobId); // ✅ must be job.id
    formData.append("resume", resume);

    try {
      setSubmitting(true);

      const res = await axiosInstance.post(
        "/applications", // ✅ CORRECT ENDPOINT
        formData
      );

      alert("Application submitted successfully");

      if (onApplied) onApplied();
      setResume(null);
    } catch (err) {
      console.error("Apply failed:", err);
      alert(err.response?.data?.msg || "Application failed");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="job-apply-form">
      <input
        type="file"
        accept=".pdf,.doc,.docx"
        onChange={(e) => setResume(e.target.files[0])}
        disabled={submitting}
      />

      <button type="submit" disabled={submitting}>
        {submitting ? "Applying..." : "Apply"}
      </button>
    </form>
  );
}
