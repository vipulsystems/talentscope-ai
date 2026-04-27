// src/components/JobFormModal.jsx
import React, { useState, useEffect } from "react";
import axiosInstance from "../../api/axiosInstance";
import "../../css/JobFormModal.css";

export default function JobFormModal({ job, onClose }) {
  const [form, setForm] = useState({
    title: "",
    description: "",
    requirements: "",
  });

  const isEdit = Boolean(job?.id);

  useEffect(() => {
    if (job) {
      setForm({
        title: job.title || "",
        description: job.description || "",
        requirements: Array.isArray(job.requirements)
          ? job.requirements.join(", ")
          : "",
      });
    }
  }, [job]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    const payload = {
      title: form.title.trim(),
      description: form.description.trim(),
      requirements: form.requirements
        .split(",")
        .map((r) => r.trim())
        .filter(Boolean),
    };

    try {
      if (isEdit) {
        await axiosInstance.put(`/jobs/${job.id}`, payload);
        alert("Job updated successfully");
      } else {
        await axiosInstance.post("/jobs", payload);
        alert("Job created successfully");
      }
      onClose();
    } catch (err) {
      console.error("Job save failed:", err);
      alert("Failed to save job. Check console.");
    }
  };

  return (
    <div className="job-modal-backdrop">
      <div className="job-modal">
        <h3>{isEdit ? "Edit Job" : "Create New Job"}</h3>

        <form onSubmit={handleSubmit} className="job-form">
          <input
            name="title"
            placeholder="Job Title"
            value={form.title}
            onChange={handleChange}
            required
          />

          <textarea
            name="description"
            placeholder="Job Description"
            rows={4}
            value={form.description}
            onChange={handleChange}
            required
          />

          <input
            name="requirements"
            placeholder="Requirements (comma separated)"
            value={form.requirements}
            onChange={handleChange}
          />

          <div className="job-form-actions">
            <button type="submit" className="btn primary">
              {isEdit ? "Update Job" : "Create Job"}
            </button>
            <button
              type="button"
              className="btn secondary"
              onClick={onClose}
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
