// src/pages/recruiter/RDAnalytics.jsx

import React, { useEffect, useState } from "react";
import axiosInstance from "../../api/axiosInstance";
import ReportCard from "../../components/common/ReportCard";
import "../../css/RDAnalytics.css";

export default function RDAnalytics() {
  const [reports, setReports] = useState([]);

  useEffect(() => {
    load();
  }, []);

  const load = async () => {
    try {
      const res = await axiosInstance.get("/analysis/reports");
      setReports(res.data || []);
    } catch (err) {
      console.error("Analytics load error:", err);
    }
  };

  return (
    <div className="rd-analytics">
      <h2>Candidate Analytics</h2>

      {reports.length === 0 && (
        <div className="empty">No reports available</div>
      )}

      {reports.map((r) => (
        <ReportCard key={r._id} report={r} />
      ))}
    </div>
  );
}