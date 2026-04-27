import React, { useState } from "react";
import { useSelector } from "react-redux";
import axiosInstance from "../../api/axiosInstance";
import "../../css/RDProfile.css";

export default function RDProfile() {
  const user = useSelector((s) => s.user.user) || {};

  const [form, setForm] = useState({
    name: user.name || "",
    company: user.company_name || "",
    contact: user.contact || "",
  });

  const save = async () => {
    try {
      await axiosInstance.put("/auth/profile", {
        name: form.name,
        company_name: form.company,
        contact: form.contact,
      });
      alert("Profile updated successfully");
    } catch (err) {
      console.error(err);
      alert("Failed to save profile");
    }
  };

  return (
    <div className="rd-profile">
      <h2>Recruiter Profile</h2>

      <div className="rd-profile-card">
        <div className="rd-profile-header">
          <div className="avatar">
            {form.name?.charAt(0)?.toUpperCase() || "R"}
          </div>
          <div>
            <h3>{form.name || "Recruiter"}</h3>
            <p>{form.company || "Company not set"}</p>
          </div>
        </div>

        <div className="rd-profile-form">
          <div className="form-group">
            <label>Full Name</label>
            <input
              value={form.name}
              onChange={(e) =>
                setForm((p) => ({ ...p, name: e.target.value }))
              }
            />
          </div>

          <div className="form-group">
            <label>Company</label>
            <input
              value={form.company}
              onChange={(e) =>
                setForm((p) => ({ ...p, company: e.target.value }))
              }
            />
          </div>

          <div className="form-group">
            <label>Contact</label>
            <input
              value={form.contact}
              onChange={(e) =>
                setForm((p) => ({ ...p, contact: e.target.value }))
              }
            />
          </div>

          <div className="form-actions">
            <button className="rd-btn rd-btn-primary" onClick={save}>
              Save Changes
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
