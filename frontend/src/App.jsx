import React, { useEffect } from "react";
import { Routes, Route, Navigate, useLocation } from "react-router-dom";
import { useSelector, useDispatch } from "react-redux";
import { setUser, logout } from "./redux/userSlice";

import HomePage from "./components/common/HomePage";
import CandidateDashboard from "./pages/candidate/CandidateDashboard";
import RecruiterDashboard from "./pages/recruiter/Dashboard";

import ProtectedRoute from "./components/common/ProtectedRoute";
import Footer from "./components/common/Footer";

import "./App.css";

export default function App() {
  const dispatch = useDispatch();
  const location = useLocation();
  const { user } = useSelector((state) => state.user);

  // ===================== INIT AUTH =====================
  useEffect(() => {
    const token = localStorage.getItem("access_token");
    const storedUser = localStorage.getItem("user");

    if (token && storedUser) {
      try {
        dispatch(
          setUser({
            user: JSON.parse(storedUser),
            access_token: token,
          })
        );
      } catch (err) {
        console.warn("Invalid stored user data", err);
        dispatch(logout());
      }
    }
  }, [dispatch]);

  // ===================== AUTO REDIRECT =====================
  const handleRootRedirect = () => {
    if (!user) return <HomePage />;

    if (user.role === "candidate") {
      return <Navigate to="/candidate" replace />;
    }

    if (user.role === "recruiter") {
      return <Navigate to="/recruiter" replace />;
    }

    return <HomePage />;
  };

  const isDashboardRoute =
    location.pathname.startsWith("/candidate") ||
    location.pathname.startsWith("/recruiter");

  return (
    <div className="app-container">
      <div className="app-content">
        <Routes>
          {/* ROOT */}
          <Route path="/" element={handleRootRedirect()} />

          {/* CANDIDATE */}
          <Route
            path="/candidate"
            element={
              <ProtectedRoute role="candidate">
                <CandidateDashboard />
              </ProtectedRoute>
            }
          />

          {/* RECRUITER */}
          <Route
            path="/recruiter"
            element={
              <ProtectedRoute role="recruiter">
                <RecruiterDashboard />
              </ProtectedRoute>
            }
          />

          {/* FALLBACK */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </div>

      {/* Footer only outside dashboards */}
      {!isDashboardRoute && <Footer />}
    </div>
  );
}