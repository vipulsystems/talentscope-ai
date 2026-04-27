// src/pages/RecruiterDashboard.jsx
import React, { useState } from "react";
import RecruiterNavbar from "../../features/recruiter/RecruiterNavbar";
import RecruiterSidebar from "../../features/recruiter/RecruiterSidebar";
import RDOverview from "./Overview";
import RDJobPostings from "./JobPostings";
import RDApplicants from "./Applicants";
import RDInterviews from "./Interviews";
import RDAnalytics from "./Analytics";
import RDProfile from "./Profile";
import "../../css/RecruiterDashboard.css";

export default function RecruiterDashboard() {
  const [view, setView] = useState("overview");
  const [selectedJobId, setSelectedJobId] = useState(null);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

  return (
    <div className="recruiter-dashboard">
      <RecruiterNavbar
        onToggleSidebar={() =>
          setSidebarCollapsed((prev) => !prev)
        }
      />

      <div className="recruiter-main">
        <RecruiterSidebar
          collapsed={sidebarCollapsed}
          activeView={view}
          onNavigate={setView}
        />

        <div className="recruiter-content">
          {view === "overview" && <RDOverview onNavigate={setView} />}

          {view === "jobpostings" && (
            <RDJobPostings
              onNavigate={setView}
              setSelectedJobId={setSelectedJobId}
            />
          )}

          {view === "applicants" && (
            <RDApplicants selectedJobId={selectedJobId} />
          )}

          {view === "interviews" && <RDInterviews />}
          {view === "analytics" && <RDAnalytics />}
          {view === "profile" && <RDProfile />}
        </div>
      </div>
    </div>
  );
}
