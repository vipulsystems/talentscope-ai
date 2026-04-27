import React, { useEffect, useState } from "react";
import axiosInstance from "../../api/axiosInstance";
import JobFormModal from "../../features/jobs/JobFormModal";
import "../../css/RDJobPostings.css";

export default function RDJobPostings({ onNavigate, setSelectedJobId }) {
  const [jobs, setJobs] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [editing, setEditing] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadJobs();
  }, []);

  // =========================
  // Load recruiter jobs
  // =========================
  const loadJobs = async () => {
    try {
      const res = await axiosInstance.get("/jobs/recruiter");
      setJobs(res.data || []);
    } catch (err) {
      console.error("Failed to load jobs", err);
    } finally {
      setLoading(false);
    }
  };

  // =========================
  // Delete job
  // =========================
  const handleDelete = async (id) => {
    if (!window.confirm("Delete this job posting?")) return;
    try {
      await axiosInstance.delete(`/jobs/${id}`);
      alert("Job deleted successfully");
      loadJobs();
    } catch (err) {
      console.error(err);
      alert("Delete failed");
    }
  };

  // =========================
  // Edit job
  // =========================
  const handleEdit = (job) => {
    setEditing(job);
    setShowModal(true);
  };

  // =========================
  // Create job
  // =========================
  const handleCreate = () => {
    setEditing(null);
    setShowModal(true);
  };

  if (loading) {
    return <div className="rd-jobpostings">Loading jobs...</div>;
  }

  return (
    <div className="rd-jobpostings">
      {/* ================= HEADER ================= */}
      <div className="jp-header">
        <h2>Job Postings</h2>
        <button className="primary" onClick={handleCreate}>
          + New Job
        </button>
      </div>

      {/* ================= JOB LIST ================= */}
      <div className="job-grid">
        {jobs.length === 0 && (
          <div className="empty">No job postings created yet</div>
        )}

        {jobs.map((job) => (
          <div className="job-card" key={job._id}>
            <h4>{job.title}</h4>
            <p className="muted">{job.description}</p>

            <div className="job-meta">
              <strong>Requirements:</strong>{" "}
              {(job.requirements || []).join(", ")}
            </div>

            <div className="job-actions">
              <button
                onClick={() => {
                  setSelectedJobId(job._id);
                  onNavigate("applicants");
                }}
              >
                View Applicants
              </button>

              <button onClick={() => handleEdit(job)}>Edit</button>

              <button
                className="danger"
                onClick={() => handleDelete(job._id)}
              >
                Delete
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* ================= MODAL ================= */}
      {showModal && (
        <JobFormModal
          job={editing}
          onClose={() => {
            setShowModal(false);
            loadJobs();
          }}
        />
      )}
    </div>
  );
}
