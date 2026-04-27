// src/pages/CandidateDashboard.jsx
import React, { useEffect, useState } from "react";
import { useSelector } from "react-redux";
import { useNavigate } from "react-router-dom";

import Navbar from "../../features/candidate/CandidateNavbar";
import Sidebar from "../../features/candidate/CandidateSidebar";
import VideoRecorder from "../../components/video/VideoRecorder";
import AnalysisResult from "../../components/analysis/AnalysisResult";
import JobCard from "../../features/jobs/JobCard";
import axiosInstance from "../../api/axiosInstance";
import PracticeInterview from "../../features/practice/PracticeInterview";


import "../../css/CandidateDashboard.css";

export default function CandidateDashboard() {
  const navigate = useNavigate();
  const user = useSelector((s) => s.user.user);

  /* ================= UI STATE ================= */
  const [view, setView] = useState("availableJobs");
  const [sidebarCollapsed, setSidebarCollapsed] = useState(true);
  const [sidebarPinned, setSidebarPinned] = useState(false);

  /* ================= DATA STATE ================= */
  const [jobs, setJobs] = useState([]);
  const [applications, setApplications] = useState([]);
  const [interviews, setInterviews] = useState([]);
  const [analysisMap, setAnalysisMap] = useState({});

  /* ================= FILTER STATE ================= */
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("All");

  /* ================= AUTH GUARD ================= */
  useEffect(() => {
    if (!user) {
      navigate("/");
      return;
    }

    if ((user.role || "").toLowerCase() !== "candidate") {
      navigate("/recruiter");
    }
  }, [user, navigate]);

  /* ================= INITIAL LOAD ================= */
  useEffect(() => {
    if (!user) return;
    loadJobs();
    loadApplications();
    loadInterviews();
  }, [user]);

  /* ================= API CALLS ================= */

  const loadJobs = async () => {
    try {
      const res = await axiosInstance.get("/jobs");
      setJobs(Array.isArray(res.data) ? res.data : []);
    } catch (err) {
      console.error("Failed to load jobs", err);
      setJobs([]);
    }
  };

  const loadApplications = async () => {
    try {
      const res = await axiosInstance.get("/applications/candidate");
      setApplications(Array.isArray(res.data) ? res.data : []);
    } catch (err) {
      console.error("Failed to load applications", err);
      setApplications([]);
    }
  };

  const loadInterviews = async () => {
    try {
      const res = await axiosInstance.get("/interviews/candidate");
      const list = Array.isArray(res.data) ? res.data : [];
      setInterviews(list);

      list.forEach((i) => {
        if (i.analysis_available) loadAnalysis(i.id);
      });
    } catch (err) {
      console.error("Failed to load interviews", err);
      setInterviews([]);
    }
  };

  const loadAnalysis = async (interviewId) => {
    try {
      const res = await axiosInstance.get(`/analysis/results/${interviewId}`);
      setAnalysisMap((prev) => ({
        ...prev,
        [interviewId]: Array.isArray(res.data) ? res.data : [],
      }));
    } catch (err) {
      console.error("Failed to load analysis", err);
    }
  };

  /* ================= ACTIONS ================= */

  const handleApply = async (jobId, resumeFile) => {
    if (!resumeFile) {
      alert("Please select a resume");
      return;
    }

    const formData = new FormData();
    formData.append("jobId", jobId);
    formData.append("resume", resumeFile);

    try {
      await axiosInstance.post("/applications", formData);
      loadApplications();
      alert("Application submitted");
    } catch (err) {
      console.error("Apply failed", err);
      alert("Failed to apply");
    }
  };

  /* ================= FILTERS ================= */

  const filteredJobs = jobs.filter((job) =>
    `${job.title} ${job.description}`
      .toLowerCase()
      .includes(search.toLowerCase())
  );

  const filteredApplications =
    statusFilter === "All"
      ? applications
      : applications.filter((a) => a.status === statusFilter);

  /* ================= UI ================= */

  return (
    <div className="candidate-root">
      {/* ===== NAVBAR ===== */}
      <Navbar
        onToggleSidebar={() => {
          setSidebarPinned((pinned) => {
            const next = !pinned;
            setSidebarCollapsed(!next); // if pinned → open
            return next;
          });
        }}
      />

      {/* ===== BODY ===== */}
      <div className="candidate-layout">
        <Sidebar
          collapsed={sidebarCollapsed}
          pinned={sidebarPinned}
          onNavigate={setView}
          active={view}
          onHoverOpen={() => {
            if (!sidebarPinned) setSidebarCollapsed(false);
          }}
          onHoverClose={() => {
            if (!sidebarPinned) setSidebarCollapsed(true);
          }}
        />

        {/* MAIN CONTENT */}
        <main className="dashboard-content">
          {/* ===== JOBS ===== */}
          {view === "availableJobs" && (
            <section className="section">
              <h2>Explore Job Openings</h2>

              <input
                className="search-input"
                placeholder="Search by role, skill, keyword..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />

              <div className="grid">
                {filteredJobs.map((job) => (
                  <JobCard key={job.id} job={job} onApply={handleApply} />
                ))}
              </div>
            </section>
          )}

          {/* ===== APPLICATIONS ===== */}
          {view === "appliedJobs" && (
            <section className="section">
              <h2>Your Applications</h2>

              <select
                className="filter-select"
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
              >
                <option value="All">All</option>
                <option value="Pending">Pending</option>
                <option value="Selected">Selected</option>
                <option value="Rejected">Rejected</option>
              </select>

              <div className="grid">
                {filteredApplications.length === 0 && (
                  <p className="muted">No applications yet.</p>
                )}

                {filteredApplications.map((app) => (
                  <div className="card" key={app.id}>
                    <h4>{app.job_title}</h4>
                    <span className={`status ${app.status.toLowerCase()}`}>
                      {app.status}
                    </span>
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* ===== INTERVIEWS ===== */}
          {view === "interviews" && (
            <section className="section">
              <h2>Scheduled Interviews</h2>

              {interviews.length === 0 && (
                <p className="muted">No interviews scheduled.</p>
              )}

              {interviews.map((it) => (
                <div className="card interview-card" key={it.id}>
                  <h4>{it.job_title}</h4>
                  <p>{new Date(it.scheduled_at).toLocaleString()}</p>

                  <span className={`status ${it.status.toLowerCase()}`}>
                    {it.status}
                  </span>

                  {it.status === "scheduled" && (
                    <VideoRecorder
                      mode="interview"
                      interviewId={it.id}
                      candidateId={user.id}
                    />
                  )}

                  {analysisMap[it.id]?.map((result) => (
                    <AnalysisResult
                      key={result._id || result.id}
                      data={result}
                    />
                  ))}
                </div>
              ))}
            </section>
          )}

          {/* ===== PRACTICE ===== */}
          {view === "practice" && (
            <section className="section">
              <h2>Practice Interview</h2>
              <PracticeInterview />
            </section>
          )}
        </main>
      </div>
    </div>
  );
}
