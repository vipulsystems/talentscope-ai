// src/components/AuthModal.jsx
import React, { useState, useEffect } from "react";
import "../../css/AuthModal.css";
import axiosInstance from "../../api/axiosInstance";
import { useDispatch } from "react-redux";
import { setUser } from "../../redux/userSlice";
import { useNavigate } from "react-router-dom";

export default function AuthModal({ isOpen, onClose, initialTab = "login" }) {
  const [isLogin, setIsLogin] = useState(initialTab === "login");
  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    role: "candidate",
  });
  const [loading, setLoading] = useState(false);

  const dispatch = useDispatch();
  const navigate = useNavigate();

  useEffect(() => {
    setIsLogin(initialTab === "login");
  }, [initialTab, isOpen]);

  if (!isOpen) return null;

  const handleChange = (field) => (e) =>
    setForm({ ...form, [field]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      if (isLogin) {
        const res = await axiosInstance.post("/auth/login", {
          email: form.email,
          password: form.password,
        });

        const { access_token, user } = res.data;
        dispatch(setUser({ user, access_token }));
        localStorage.setItem("access_token", access_token);
        localStorage.setItem("user", JSON.stringify(user));

        onClose();
        navigate(
          user.role === "recruiter"
            ? "/recruiterDashboard"
            : "/candidateDashboard"
        );
      } else {
        await axiosInstance.post("/auth/register", form);
        alert("Registered successfully — please login");
        setIsLogin(true);
      }
    } catch (err) {
      alert(err.response?.data?.msg || "Authentication failed");
    }
    setLoading(false);
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        {/* LEFT IMAGE PANEL */}
        <div className="modal-left">
          <div className="image-overlay">
            {/* <h2>Hire Smarter</h2> */}
            <p>
              AI-powered interviews, emotion analysis, and intelligent
              resume matching all in one platform.
            </p>
          </div>
        </div>

        {/* RIGHT FORM PANEL */}
        <div className="modal-right">
          <button className="close-btn" onClick={onClose}>✕</button>

          <div className="tabs">
            <button
              className={isLogin ? "active" : ""}
              onClick={() => setIsLogin(true)}
            >
              Login
            </button>
            <button
              className={!isLogin ? "active" : ""}
              onClick={() => setIsLogin(false)}
            >
              Sign Up
            </button>
          </div>

          <h2>{isLogin ? "Welcome Back" : "Create Account"}</h2>

          <form onSubmit={handleSubmit}>
            {!isLogin && (
              <input
                placeholder="Full name"
                value={form.name}
                onChange={handleChange("name")}
                required
              />
            )}

            <input
              placeholder="Email address"
              type="email"
              value={form.email}
              onChange={handleChange("email")}
              required
            />

            <input
              placeholder="Password"
              type="password"
              value={form.password}
              onChange={handleChange("password")}
              required
            />

            {!isLogin && (
              <select value={form.role} onChange={handleChange("role")}>
                <option value="candidate">Candidate</option>
                <option value="recruiter">Recruiter</option>
              </select>
            )}

            <button type="submit" disabled={loading}>
              {loading
                ? "Please wait..."
                : isLogin
                ? "Login"
                : "Create Account"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
