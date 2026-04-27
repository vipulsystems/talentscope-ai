import React, { useState, useRef, useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { logout } from "../../redux/userSlice";
import { FaBars, FaUserCircle, FaSignOutAlt } from "react-icons/fa";
import '../../css/BaseNavbar.css';

export default function BaseNavbar({ onToggleSidebar, logo }) {
  const dispatch = useDispatch();
  const user = useSelector((s) => s.user.user);

  const [open, setOpen] = useState(false);
  const ref = useRef(null);
  
  useEffect(() => {
    const handler = (e) => {
      if (ref.current && !ref.current.contains(e.target)) {
        setOpen(false);
      }
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const handleLogout = () => {
    dispatch(logout());
    setOpen(false);
  };

  return (
    <header className="base-navbar">
      <div className="navbar-left">
        {onToggleSidebar && (
          <button className="hamburger" onClick={onToggleSidebar}>
            <FaBars />
          </button>
        )}

        <div className="brand">
          <img src={logo} alt="logo" />
        </div>
      </div>

      <div className="navbar-right" ref={ref}>
        <button className="avatar-btn" onClick={() => setOpen((v) => !v)}>
          <div className="avatar-circle">
            {user?.name?.charAt(0).toUpperCase() || "U"}
          </div>
        </button>

        {open && (
          <div className="profile-dropdown">
            <div className="profile-info">
              <FaUserCircle />
              <div>
                <div>{user?.name}</div>
                <div>{user?.email}</div>
              </div>
            </div>

            <button onClick={handleLogout}>
              <FaSignOutAlt /> Logout
            </button>
          </div>
        )}
      </div>
    </header>
  );
}