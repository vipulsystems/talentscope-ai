import React, { useEffect, useRef } from "react";
import "../css/ProfileMenu.css";

export default function ProfileMenu({ user, onLogout, onClose }) {
  const ref = useRef();

  // close when clicking outside
  useEffect(() => {
    const handler = (e) => {
      if (ref.current && !ref.current.contains(e.target)) {
        onClose();
      }
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, [onClose]);

  return (
    <div className="profile-menu" ref={ref}>
      <div className="profile-header">
        <div className="avatar">
          {user?.name?.charAt(0).toUpperCase()}
        </div>
        <div>
          <h4>{user.name}</h4>
          <p>{user.email}</p>
        </div>
      </div>

      <div className="profile-actions">
        {user.resume_filename && (
          <a
            href={`http://127.0.0.1:5000/api/v1/applications/resumes/${user.resume_filename}`}
            target="_blank"
            rel="noreferrer"
          >
            📄 View Resume
          </a>
        )}

        <button onClick={onLogout}>🚪 Logout</button>
      </div>
    </div>
  );
}
