import React, { useState } from "react";
import "../../css/JobCard.css";

export default function JobCard({ job, onApply }) {
  const [resume, setResume] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  const handleApply = async () => {
    if (!resume) {
      alert("Please upload your resume before applying");
      return;
    }

    try {
      setSubmitting(true);
      await onApply(job.id, resume);
      alert("Application submitted successfully");
      setResume(null);
    } catch (err) {
      alert("Failed to apply");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="job-card">
      <div className="job-card-header">
        <h3>{job.title}</h3>
        <span className="job-tag">Open</span>
      </div>

      <p className="job-description">
        {job.description}
      </p>

      <div className="job-skills">
        {job.requirements?.map((skill, idx) => (
          <span key={idx} className="skill-chip">
            {skill}
          </span>
        ))}
      </div>

      <div className="job-card-footer">
        <label className="resume-upload">
          <input
            type="file"
            accept=".pdf,.doc,.docx"
            onChange={(e) => setResume(e.target.files[0])}
          />
          {resume ? resume.name : "Upload Resume"}
        </label>

        <button
          className="apply-btn"
          onClick={handleApply}
          disabled={submitting}
        >
          {submitting ? "Applying..." : "Apply"}
        </button>
      </div>
    </div>
  );
}
