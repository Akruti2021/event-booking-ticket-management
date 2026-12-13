import { useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import {
  Ticket,
  LogOut,
  ShieldCheck,
  CalendarDays,
  BookmarkCheck,
  User,
  Menu,
  X,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout, isAdmin } = useAuth();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  if (!user) return null;

  const handleLogout = () => {
    setMobileOpen(false);
    logout();
    navigate("/login");
  };

  const navLinkClass = ({ isActive }) =>
    `flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all ${
      isActive
        ? "bg-indigo-600 text-white shadow-md shadow-indigo-950/40"
        : "text-slate-300 hover:bg-slate-800 hover:text-white"
    }`;

  const SidebarContent = () => (
    <>
      <div className="p-5">
        <div className="flex items-center justify-between px-2 py-2 mb-8">
          <div className="flex items-center gap-2.5">
            <div className="bg-indigo-600 p-2 rounded-lg">
              <Ticket className="w-6 h-6 text-white" />
            </div>
            <span className="font-bold text-xl tracking-tight text-white">EventPass</span>
          </div>
          <button
            type="button"
            onClick={() => setMobileOpen(false)}
            className="md:hidden p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800"
            aria-label="Close menu"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="space-y-2">
          <NavLink
            to="/"
            end
            onClick={() => setMobileOpen(false)}
            className={navLinkClass}
          >
            <CalendarDays className="w-5 h-5" />
            <span>Events</span>
          </NavLink>

          <NavLink
            to="/bookings"
            onClick={() => setMobileOpen(false)}
            className={navLinkClass}
          >
            <BookmarkCheck className="w-5 h-5" />
            <span>My Bookings</span>
          </NavLink>

          {isAdmin && (
            <NavLink
              to="/admin"
              onClick={() => setMobileOpen(false)}
              className={navLinkClass}
            >
              <ShieldCheck className="w-5 h-5 text-amber-400" />
              <span>Admin Panel</span>
            </NavLink>
          )}
        </nav>
      </div>

      <div className="p-4 border-t border-slate-800 bg-slate-950/40">
        <div className="flex items-center gap-3 px-2 py-2 mb-3">
          <div className="w-9 h-9 rounded-full bg-indigo-500/20 border border-indigo-400/30 flex items-center justify-center text-indigo-300 font-semibold shrink-0">
            <User className="w-4 h-4" />
          </div>
          <div className="overflow-hidden">
            <p className="text-sm font-semibold text-white truncate">{user.name}</p>
            <p className="text-xs text-slate-400 uppercase tracking-wider">{user.role}</p>
          </div>
        </div>

        <button
          onClick={handleLogout}
          className="w-full flex items-center justify-center gap-2 bg-slate-800 hover:bg-red-600 text-slate-200 hover:text-white px-4 py-2.5 rounded-xl text-sm font-medium transition-colors cursor-pointer"
        >
          <LogOut className="w-4 h-4" />
          <span>Logout</span>
        </button>
      </div>
    </>
  );

  return (
    <>
      {/* Mobile Top Header (< 768px) */}
      <header className="md:hidden sticky top-0 z-30 bg-slate-900 text-white px-4 py-3 flex items-center justify-between border-b border-slate-800">
        <div className="flex items-center gap-2">
          <div className="bg-indigo-600 p-1.5 rounded-lg">
            <Ticket className="w-5 h-5 text-white" />
          </div>
          <span className="font-bold text-lg tracking-tight">EventPass</span>
        </div>

        <button
          type="button"
          onClick={() => setMobileOpen(true)}
          className="p-2 rounded-lg bg-slate-800 text-slate-200 hover:text-white"
          aria-label="Open menu"
        >
          <Menu className="w-5 h-5" />
        </button>
      </header>

      {/* Mobile Slide-Over Drawer */}
      {mobileOpen && (
        <div className="md:hidden fixed inset-0 z-40 flex">
          <div
            className="fixed inset-0 bg-slate-950/60 backdrop-blur-xs"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="relative z-50 w-72 max-w-[80vw] bg-slate-900 text-white flex flex-col justify-between h-full shadow-2xl">
            <SidebarContent />
          </aside>
        </div>
      )}

      {/* Desktop Fixed Left Sidebar (>= 768px) */}
      <aside className="hidden md:flex w-64 bg-slate-900 text-white flex-col justify-between shrink-0 border-r border-slate-800 sticky top-0 h-screen">
        <SidebarContent />
      </aside>
    </>
  );
}