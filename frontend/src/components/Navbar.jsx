import { Link, useNavigate } from "react-router-dom";
import { Ticket, LogOut, ShieldCheck, CalendarDays } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout, isAdmin } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <nav className="bg-slate-900 text-white shadow-md">
      <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2 font-bold text-xl text-indigo-400">
          <Ticket className="w-6 h-6" />
          <span>EventPass</span>
        </Link>

        {user && (
          <div className="flex items-center gap-6 text-sm font-medium">
            <Link to="/" className="flex items-center gap-1 hover:text-indigo-300">
              <CalendarDays className="w-4 h-4" /> Events
            </Link>
            <Link to="/bookings" className="hover:text-indigo-300">
              My Bookings
            </Link>
            {isAdmin && (
              <Link to="/admin" className="flex items-center gap-1 text-amber-400 hover:text-amber-300">
                <ShieldCheck className="w-4 h-4" /> Admin Panel
              </Link>
            )}
            <div className="flex items-center gap-3 pl-4 border-l border-slate-700">
              <span className="text-slate-300">{user.name}</span>
              <button
                onClick={handleLogout}
                className="flex items-center gap-1 bg-slate-800 hover:bg-red-600 px-3 py-1.5 rounded-md transition"
              >
                <LogOut className="w-4 h-4" /> Logout
              </button>
            </div>
          </div>
        )}
      </div>
    </nav>
  );
}