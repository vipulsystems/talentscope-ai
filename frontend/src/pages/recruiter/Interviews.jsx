import React, { useEffect, useState } from "react";
import axiosInstance from "../../api/axiosInstance";
import "../../css/RDInterviews.css";

export default function RDInterviews() {
  const [interviews, setInterviews] = useState([]);
  const [loading, setLoading] = useState(true);

  // ===============================
  // Load interviews on mount
  // ===============================
  useEffect(() => {
    loadInterviews();
  }, []);

  // ===============================
  // Fetch interviews (backend-supported)
  // ===============================
  const loadInterviews = async () => {
    setLoading(true);
    try {
      // BACKEND SUPPORTS THIS ONLY
      const res = await axiosInstance.get("/interviews/recruiter");
      setInterviews(res.data || []);
    } catch (err) {
      console.error("Failed to load interviews", err);
      setInterviews([]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="rd-interviews">
      <h2>Scheduled Interviews</h2>

      {loading && <div>Loading interviews...</div>}

      {!loading && interviews.length === 0 && (
        <div className="empty-state">
          No interviews scheduled yet
        </div>
      )}

      <div className="interview-list">
        {interviews.map((it) => (
          <div key={it._id} className="interview-item">
            <div className="it-left">
              <div className="it-job">
                Job ID: {it.job_id}
              </div>

              <div className="it-time">
                {it.scheduled_at
                  ? new Date(it.scheduled_at).toLocaleString()
                  : "Time not set"}
              </div>

              <span className={`status-badge ${it.status}`}>
                {it.status}
              </span>
            </div>

            <div className="it-right">
              <button
                className="secondary"
                onClick={() =>
                  alert(
                    `Interview ID: ${it._id}\nCandidate ID: ${it.candidate_id}`
                  )
                }
              >
                View Details
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
