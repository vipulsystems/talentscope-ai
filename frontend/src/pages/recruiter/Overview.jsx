// src/pages/recruiter/Overview.jsx

import React, { useEffect, useState } from "react";
import axiosInstance from "../../api/axiosInstance";

import KpiCard from "../../components/common/KpiCard";
import StatusBadge from "../../components/common/StatusBadge";

import "../../css/Overview.css";

export default function RDOverview({ onNavigate }) {
  const [counts, setCounts] = useState({
    jobs: 0,
    applications: 0,
    interviews: 0,
    shortlisted: 0,
  });

  const [recentApps, setRecentApps] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadOverview();
    loadRecentApplications();
  }, []);

  // =========================
  // Load overview counts
  // =========================
  const loadOverview = async () => {
    try {
      const res = await axiosInstance.get("/recruiter/overview");

      setCounts({
        jobs: res.data.jobs || 0,
        applications: res.data.applications || 0,
        interviews: res.data.interviews || 0,
        shortlisted: res.data.shortlisted || 0,
      });
    } catch (err) {
      console.error("Failed to load overview", err);
    } finally {
      setLoading(false);
    }
  };

  // =========================
  // Load recent applications
  // =========================
  const loadRecentApplications = async () => {
    try {
      const res = await axiosInstance.get(
        "/recruiter/recent-applications"
      );
      setRecentApps(res.data || []);
    } catch (err) {
      console.error("Failed to load recent applications", err);
      setRecentApps([]);
    }
  };

  if (loading) {
    return <div className="rd-overview">Loading overview...</div>;
  }

  return (
    <div className="rd-overview">
      <h2>Recruiter Overview</h2>

      {/* ================= KPI CARDS ================= */}
      <div className="rd-cards">
        <KpiCard title="Jobs Posted" value={counts.jobs} />
        <KpiCard title="Applications" value={counts.applications} />
        <KpiCard title="Interviews" value={counts.interviews} />
        <KpiCard title="Shortlisted" value={counts.shortlisted} />
      </div>

      {/* ================= RECENT APPLICATIONS ================= */}
      <section className="rd-recent">
        <h3>Recent Applications</h3>

        <div className="recent-list">
          {recentApps.length === 0 && (
            <div className="empty">No recent applications</div>
          )}

          {recentApps.map((a) => (
            <div className="recent-item" key={a._id}>
              <div className="ri-left">
                <div className="ri-name">
                  {a.candidate_name || "Candidate"}
                </div>
                <div className="ri-job">
                  {a.job_title || "Job"}
                </div>
              </div>

              <div className="ri-right">
                <StatusBadge status={a.status} />
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* ================= ACTIONS ================= */}
      <div className="rd-actions">
        <button
          className="primary"
          onClick={() => onNavigate("jobpostings")}
        >
          Create Job Posting
        </button>

        <button
          className="secondary"
          onClick={() => onNavigate("applicants")}
        >
          View Applicants
        </button>
      </div>
    </div>
  );
}