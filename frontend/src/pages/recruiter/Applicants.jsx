import React, { useEffect, useState } from "react";
import axiosInstance from "../../api/axiosInstance";
import "../../css/RDApplicants.css";

export default function RDApplicants({ selectedJobId }) {
  const [jobs, setJobs] = useState([]);
  const [jobId, setJobId] = useState(selectedJobId || "");
  const [applications, setApplications] = useState([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);

  // ===============================
  // Load jobs on mount
  // ===============================
  useEffect(() => {
    loadJobs();
  }, []);

  // ===============================
  // Load applications when job changes
  // ===============================
  useEffect(() => {
    if (jobId) {
      loadApplications(jobId);
    }
  }, [jobId]);

  // ===============================
  // Fetch recruiter jobs
  // ===============================
  const loadJobs = async () => {
    try {
      const res = await axiosInstance.get("/jobs/recruiter");
      const data = res.data || [];
      setJobs(data);

      // Auto-select first job
      if (!jobId && data.length > 0) {
        setJobId(data[0]._id);
      }
    } catch (err) {
      console.error("Failed to load jobs", err);
    }
  };

  // ===============================
  // Fetch applications
  // ===============================
  const loadApplications = async (jid) => {
    setLoading(true);
    try {
      const res = await axiosInstance.get(`/applications/job/${jid}`);
      setApplications(res.data || []);
    } catch (err) {
      console.error("Failed to load applications", err);
      setApplications([]);
    } finally {
      setLoading(false);
    }
  };

  // ===============================
  // Update status
  // ===============================
  const changeStatus = async (appId, status) => {
    if (!window.confirm(`Change status to ${status}?`)) return;

    try {
      await axiosInstance.put(`/applications/${appId}/status`, { status });

      // Update UI instantly
      setApplications((prev) =>
        prev.map((a) =>
          a.id === appId ? { ...a, status } : a
        )
      );
    } catch (err) {
      console.error(err);
      alert("Status update failed");
    }
  };

  // ===============================
  // View profile
  // ===============================
  const viewProfile = (app) => {
    alert(
      `Candidate: ${app.candidate_name}\n` +
      `Email: ${app.candidate_email}`
    );
  };

  // ===============================
  // Filter applications
  // ===============================
  const filtered = applications.filter((a) => {
    const q = search.toLowerCase();
    return (
      !q ||
      a.candidate_name?.toLowerCase().includes(q) ||
      a.candidate_email?.toLowerCase().includes(q)
    );
  });

  return (
    <div className="rd-applicants">
      <h2>Applicants</h2>

      {/* ================= CONTROLS ================= */}
      <div className="apps-controls">
        <select
          value={jobId}
          onChange={(e) => setJobId(e.target.value)}
        >
          {jobs.map((j) => (
            <option key={j._id} value={j._id}>
              {j.title}
            </option>
          ))}
        </select>

        <input
          placeholder="Search by name or email"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>

      {/* ================= LIST ================= */}
      <div className="app-list">
        {loading && <div>Loading applications...</div>}

        {!loading && filtered.length === 0 && (
          <div>No applicants found</div>
        )}

        {filtered.map((a) => (
          <div className="app-card" key={a.id}>
            {/* LEFT */}
            <div className="app-left">
              <div className="app-name">
                {a.candidate_name}
              </div>

              <div className="app-meta">
                Applied on:{" "}
                {a.applied_at
                  ? new Date(a.applied_at).toLocaleString()
                  : "—"}
              </div>
            </div>

            {/* RIGHT */}
            <div className="app-right">
              <span className={`status-badge ${a.status}`}>
                {a.status}
              </span>

              <div className="app-actions">
                <button onClick={() => viewProfile(a)}>
                  View
                </button>

                <button
                  onClick={() => changeStatus(a.id, "selected")}
                >
                  Select
                </button>

                <button
                  className="danger"
                  onClick={() => changeStatus(a.id, "rejected")}
                >
                  Reject
                </button>

                <button
                  className="secondary"
                  onClick={() =>
                    changeStatus(a.id, "interview")
                  }
                >
                  Schedule Interview
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}