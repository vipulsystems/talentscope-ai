import React from "react";
import logo from "../../assets/HV.png";
import "../../css/Footer.css";

const footerLinks = [
  {
    title: "Company",
    links: ["About Us", "Our Team", "Careers", "Contact"],
  },
  {
    title: "Product",
    links: ["Features", "Pricing", "Demo", "Roadmap"],
  },
  {
    title: "Resources",
    links: ["Blog", "Documentation", "Guides", "AI Research"],
  },
  {
    title: "Support",
    links: ["FAQ", "Email Support", "Help Center", "Privacy Policy"],
  },
];

export default function Footer() {
  return (
    <footer className="footer">
      <div className="footer-container">

        {/* ================= TOP ================= */}
        <div className="footer-top">

          {/* BRAND */}
          <div className="footer-brand">
            <img src={logo} alt="HireVision Logo" className="footer-logo" />
            <p>
              AI-powered recruitment platform that evaluates candidates using
              video analysis, NLP, and machine learning.
            </p>

            <div className="footer-socials">
              <a href="#" aria-label="LinkedIn">in</a>
              <a href="#" aria-label="GitHub">gh</a>
              <a href="#" aria-label="Instagram">ig</a>
            </div>
          </div>

          {/* LINKS */}
          <div className="footer-links">
            {footerLinks.map((section) => (
              <div className="footer-col" key={section.title}>
                <h4>{section.title}</h4>
                <ul>
                  {section.links.map((link) => (
                    <li key={link}>
                      <a href="#">{link}</a>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>

        </div>

        {/* ================= BOTTOM ================= */}
        <div className="footer-bottom">
          <img src={logo} alt="HireVision" className="footer-logo-small" />
          <span>
            © {new Date().getFullYear()} HireVision — AI Interview Intelligence Platform
          </span>
        </div>

      </div>
    </footer>
  );
}