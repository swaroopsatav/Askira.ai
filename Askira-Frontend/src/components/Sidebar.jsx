import { Link } from "react-router-dom";
import {
  LayoutDashboard,
  Users,
  Settings,
  BarChart2,
  MessageSquare,
  FileText,
  FileEdit,
  UserPlus,
} from "lucide-react";

function Sidebar({ isOpen, onClose }) {
  const linkClass =
    "text-lg text-gray-800 hover:text-blue-600 transition duration-200 ease-in-out flex items-center";

  return (
    <div
      className={`fixed top-0 left-0 h-full w-64 bg-white shadow-lg text-gray-800 z-50 transform transition-transform duration-300 ease-in-out ${
        isOpen ? "translate-x-0" : "-translate-x-full"
      }`}
    >
      {/* Header */}
      <div className="p-6 flex justify-between items-center border-b border-gray-200">
        <h2 className="text-2xl font-semibold text-gray-800">Admin Panel</h2>
        <button
          onClick={onClose}
          className="text-gray-800 text-2xl focus:outline-none"
          aria-label="Close sidebar"
          title="Close sidebar"
        >
          &times;
        </button>
      </div>

      {/* Menu Items */}
      <ul className="p-6 space-y-4">
        <li>
          <Link to="/admin/dashboard" className={linkClass} onClick={onClose}>
            <LayoutDashboard className="w-5 h-5 mr-3 text-gray-600" />
            Dashboard
          </Link>
        </li>
        <li>
          <Link to="/admin/listusers" className={linkClass} onClick={onClose}>
            <Users className="w-5 h-5 mr-3 text-gray-600" />
            Users
          </Link>
        </li>
        <li>
          <Link to="/admin/users/add" className={linkClass} onClick={onClose}>
            <UserPlus className="w-5 h-5 mr-3 text-gray-600" />
            Add User
          </Link>
        </li>
        <li>
          <Link to="/admin/chat-sessions" className={linkClass} onClick={onClose}>
            <MessageSquare className="w-5 h-5 mr-3 text-gray-600" />
            Chat Sessions
          </Link>
        </li>
        <li>
          <Link to="/admin/reports" className={linkClass} onClick={onClose}>
            <FileText className="w-5 h-5 mr-3 text-gray-600" />
            Reports
          </Link>
        </li>
        <li>
          <Link to="/admin/static-pages" className={linkClass} onClick={onClose}>
            <FileEdit className="w-5 h-5 mr-3 text-gray-600" />
            Static Pages
          </Link>
        </li>
        <li>
          <Link to="/progress" className={linkClass} onClick={onClose}>
            <BarChart2 className="w-5 h-5 mr-3 text-gray-600" />
            Progress Tracking
          </Link>
        </li>
        <li>
          <Link to="/settings" className={linkClass} onClick={onClose}>
            <Settings className="w-5 h-5 mr-3 text-gray-600" />
            Settings
          </Link>
        </li>
      </ul>
    </div>
  );
}

export default Sidebar;
