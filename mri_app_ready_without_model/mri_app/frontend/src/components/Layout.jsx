import React, { useState, useEffect } from "react";
import { Outlet, useNavigate, useLocation } from "react-router-dom";
import { motion } from "framer-motion";
import { useAuth } from "../context/AuthContext";
import {
  LayoutDashboard,
  Upload,
  Users,
  UserCheck,
  History,
  User,
  Settings,
  LogOut,
  Menu,
  X,
  Brain,
  MessageCircle,
  Activity,
} from "lucide-react";

export default function Layout() {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, logout } = useAuth();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const menuItems = [
    { path: "/dashboard", icon: LayoutDashboard, label: "Dashboard" },
    { path: "/dashboard/upload", icon: Upload, label: "Scan Analysis" },
    { path: "/assistant", icon: MessageCircle, label: "AI Assistant" },
    { path: "/diabetes", icon: Activity, label: "Diabetes & Metabolic" },
    { path: "/dashboard/doctors", icon: UserCheck, label: "Doctors" },
    { path: "/dashboard/patients", icon: Users, label: "Patients" },
    { path: "/dashboard/history", icon: History, label: "History" },
    { path: "/dashboard/profile", icon: User, label: "Profile" },
    { path: "/dashboard/settings", icon: Settings, label: "Settings" },
  ];

  // Debug: Log menu items on mount
  useEffect(() => {
    console.log("📋 Menu items loaded:", menuItems.map(item => item.label));
    console.log("📍 Current location:", location.pathname);
  }, [location.pathname]);

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="app-layout">
      {/* Sidebar */}
      <motion.aside
        className={`sidebar ${sidebarOpen ? "open" : ""}`}
        initial={{ x: -300 }}
        animate={{ x: sidebarOpen ? 0 : -300 }}
        transition={{ type: "spring", damping: 25, stiffness: 200 }}
      >
        <div className="sidebar-header">
          <div className="logo-container">
            <Brain className="logo-icon" />
            <span className="logo-text">NEUROHEAL</span>
          </div>
          <button 
            className="close-sidebar" 
            onClick={() => setSidebarOpen(false)}
            aria-label="Close sidebar"
            title="Close sidebar"
          >
            <X size={24} />
          </button>
        </div>

        <nav className="sidebar-nav">
          {menuItems.map((item) => {
            const Icon = item.icon;
            const isActive = location.pathname === item.path;
            return (
              <motion.button
                key={item.path}
                className={`nav-item ${isActive ? "active" : ""}`}
                onClick={() => {
                  navigate(item.path);
                  setSidebarOpen(false);
                }}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <Icon size={20} />
                <span>{item.label}</span>
              </motion.button>
            );
          })}
        </nav>

        <div className="sidebar-footer">
          <div className="user-info">
            <div className="user-avatar">
              {user?.name?.charAt(0).toUpperCase() || "U"}
            </div>
            <div className="user-details">
              <div className="user-name">{user?.name || "User"}</div>
              <div className="user-role">{user?.role || "Patient"}</div>
            </div>
          </div>
          <button className="logout-btn" onClick={handleLogout}>
            <LogOut size={18} />
            <span>Logout</span>
          </button>
        </div>
      </motion.aside>

      {/* Main Content */}
      <div className="main-content">
        {/* Top Bar */}
        <header className="topbar">
          <button
            className="menu-toggle"
            onClick={() => setSidebarOpen(!sidebarOpen)}
            aria-label="Toggle sidebar menu"
            title="Toggle sidebar menu"
          >
            <Menu size={24} />
          </button>
          <div className="topbar-title">
            {menuItems.find((item) => item.path === location.pathname)?.label ||
              "NEUROHEAL"}
          </div>
          <div className="topbar-actions">
            <button className="about-btn" onClick={() => navigate("/about")}>
              About Us
            </button>
          </div>
        </header>

        {/* Page Content */}
        <main className="page-content">
          <motion.div
            key={location.pathname}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.3 }}
          >
            <Outlet />
          </motion.div>
        </main>
      </div>

      {/* Overlay for mobile */}
      {sidebarOpen && (
        <motion.div
          className="sidebar-overlay"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={() => setSidebarOpen(false)}
        />
      )}
    </div>
  );
}

