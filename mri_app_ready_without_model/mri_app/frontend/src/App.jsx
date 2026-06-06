import React from "react";
import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import Home from "./pages/Home";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import Upload from "./components/Upload";
import AboutUs from "./pages/AboutUs";
import HealthAssistant from "./pages/HealthAssistant";
import Diabetes from "./pages/Diabetes";
import DoctorRecords from "./pages/DoctorRecords";
import PatientRecords from "./pages/PatientRecords";
import History from "./pages/History";
import Profile from "./pages/Profile";
import Settings from "./pages/Settings";
import Layout from "./components/Layout";
import { useAuth } from "./context/AuthContext";
import "./index.css";

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();
  
  // Wait for auth to finish loading before checking
  if (loading) {
    return (
      <div style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        height: '100vh',
        fontSize: '18px',
        color: '#1c82ad'
      }}>
        Loading...
      </div>
    );
  }
  
  // Debug logging
  console.log("🔒 ProtectedRoute check - User:", user ? "Logged in" : "Not logged in");
  
  return user ? children : <Navigate to="/login" />;
}

function App() {
  return (
    <Router>
      <AnimatePresence mode="wait">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/about" element={<AboutUs />} />
          <Route 
            path="/assistant" 
            element={
              <React.Suspense fallback={<div>Loading AI Assistant...</div>}>
                <HealthAssistant />
              </React.Suspense>
            } 
          />
          <Route path="/diabetes" element={<Diabetes />} />
          
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }
          >
            <Route index element={<Dashboard />} />
            <Route path="upload" element={<Upload />} />
            <Route path="doctors" element={<DoctorRecords />} />
            <Route path="patients" element={<PatientRecords />} />
            <Route path="history" element={<History />} />
            <Route path="profile" element={<Profile />} />
            <Route path="settings" element={<Settings />} />
          </Route>
        </Routes>
      </AnimatePresence>
    </Router>
  );
}

export default App;
