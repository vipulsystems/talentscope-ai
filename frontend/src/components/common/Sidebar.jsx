import React, { useEffect, useState } from "react";
import '../../css/BaseSidebar.css';

export default function BaseSidebar({ items, active, onNavigate, className }) {
  const [collapsed, setCollapsed] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => setCollapsed(true), 5000);
    return () => clearTimeout(timer);
  }, []);

  return (
    <aside
      className={`base-sidebar ${className} ${collapsed ? "collapsed" : ""}`}
      onMouseEnter={() => setCollapsed(false)}
      onMouseLeave={() => setCollapsed(true)}
    >
      <nav>
        {items.map((item) => (
          <button
            key={item.key}
            className={`base-sidebar-item ${active === item.key ? "active" : ""}`}
            onClick={() => onNavigate(item.key)}
            title={collapsed ? item.label : ""}
          >
            <span className="base-icon">{item.icon}</span>
            {!collapsed && <span className="base=label">{item.label}</span>}
          </button>
        ))}
      </nav>
    </aside>
  );
}