import {
  LayoutDashboard,
  Briefcase,
  Users,
  Calendar,
  BarChart3,
  User,
} from "lucide-react";

import BaseSidebar from "../../components/common/Sidebar";

export default function RecruiterSidebar(props) {
  const items = [
    { key: "overview", label: "Overview", icon: <LayoutDashboard size={18} /> },
    { key: "jobpostings", label: "Job Postings", icon: <Briefcase size={18} /> },
    { key: "applicants", label: "Applicants", icon: <Users size={18} /> },
    { key: "interviews", label: "Interviews", icon: <Calendar size={18} /> },
    { key: "analytics", label: "Analytics", icon: <BarChart3 size={18} /> },
    { key: "profile", label: "Profile", icon: <User size={18} /> },
  ];

  return <BaseSidebar {...props} items={items} className="recruiter-sidebar" />;
}