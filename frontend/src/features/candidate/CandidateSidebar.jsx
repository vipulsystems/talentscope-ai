import { FaBriefcase, FaClipboardList, FaVideo, FaKeyboard } from "react-icons/fa";
import BaseSidebar from "../../components/common/Sidebar";

export default function CandidateSidebar(props) {
  const items = [
    { key: "availableJobs", label: "Available Jobs", icon: <FaBriefcase /> },
    { key: "appliedJobs", label: "Applied Jobs", icon: <FaClipboardList /> },
    { key: "interviews", label: "Interviews", icon: <FaVideo /> },
    { key: "practice", label: "Practice", icon: <FaKeyboard /> },
  ];

  return <BaseSidebar {...props} items={items} className="sidebar" />;
}