import React, { useState, useEffect } from "react";
import AuthModal from "../../features/auth/AuthModal";
import logo from "../../assets/HireVision.png";
import "../../css/HomePage.css";
import CandidateNavbar from "../../features/candidate/CandidateNavbar";

export default function HomePage() {
  const [showAuth, setShowAuth] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => setShowAuth(true), 3000);
    return () => clearTimeout(timer);
  }, []);

  return (
    <div className="homepage">
      <CandidateNavbar logo={logo} onLoginClick={() => setShowAuth(true)} />

      <section className="hero-section">
        <div className="hero-text">
          <h1>Welcome to HireVision</h1>
          <p>
            Discover the perfect candidates or find your dream job with smart matching.
          </p>
          <button className="get-started-btn" onClick={() => setShowAuth(true)}>
            Get Started
          </button>
        </div>
        <div className="hero-image">
          <img src={logo} alt="Hero Illustration" />
        </div>
      </section>

      <section className="features-section">
        <h2>Features</h2>
        <div className="features-grid">
          <div className="feature-card">
            <h3>Automated Interview Analysis</h3>
            <p>Facial emotion detection, speech analysis, and sentiment scoring — automated and impartial.</p>
          </div>
          <div className="feature-card">
            <h3>Resume ⇄ Job Matching</h3>
            <p>Semantic and keyword matching to score resume-job fit. Configurable threshold for relevance.</p>
          </div>
          <div className="feature-card">
            <h3>Actionable Reports</h3>
            <p>Detailed reports for recruiters and feedback for candidates to help them improve.</p>
          </div>
        </div>
      </section>

      <AuthModal isOpen={showAuth} onClose={() => setShowAuth(false)} />
    </div>
  );
}
