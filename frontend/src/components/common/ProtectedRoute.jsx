// src/components/common/ProtectedRoute.jsx
import React from "react";
import { useSelector } from "react-redux";
import { Navigate } from "react-router-dom";

export default function ProtectedRoute({ children, role }) {
  const { user, loading } = useSelector((state) => state.user);

  // ===================== LOADING STATE =====================
  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <p className="text-gray-500 text-lg">Loading...</p>
      </div>
    );
  }

  // ===================== NOT AUTHENTICATED =====================
  if (!user) {
    return <Navigate to="/" replace />;
  }

  // ===================== ROLE-BASED ACCESS =====================
  if (role) {
    const allowedRoles = Array.isArray(role) ? role : [role];

    if (!allowedRoles.includes(user.role)) {
      // Redirect to correct dashboard based on role
      if (user.role === "recruiter") {
        return <Navigate to="/recruiter" replace />;
      } else {
        return <Navigate to="/candidate" replace />;
      }
    }
  }

  // ===================== AUTHORIZED =====================
  return children;
}