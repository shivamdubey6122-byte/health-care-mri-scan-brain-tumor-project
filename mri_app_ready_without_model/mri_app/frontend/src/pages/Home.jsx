import React from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Brain, LogIn, UserPlus, MessageCircle, ArrowRight, Sparkles, Activity } from "lucide-react";

export default function Home() {
  const navigate = useNavigate();

  const features = [
    {
      icon: Brain,
      title: "AI-Powered Detection",
      description: "Advanced machine learning for accurate brain tumor detection",
    },
    {
      icon: MessageCircle,
      title: "AI Health Assistant",
      description: "Get instant answers to your health-related questions",
    },
    {
      icon: Sparkles,
      title: "Fast & Accurate",
      description: "Get results in seconds with our optimized system",
    },
  ];

  return (
    <div className="home-page">
      {/* Hero Section */}
      <motion.section
        className="home-hero"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
      >
        <motion.div
          className="hero-logo"
          initial={{ scale: 0, rotate: -180 }}
          animate={{ scale: 1, rotate: 0 }}
          transition={{ delay: 0.2, type: "spring", stiffness: 200 }}
        >
          <Brain size={80} />
        </motion.div>
        
        <motion.h1
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
        >
          NEUROHEAL
        </motion.h1>
        
        <motion.p
          className="hero-tagline"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
        >
          Revolutionizing Brain Tumor Detection with AI
        </motion.p>
        
        <motion.p
          className="hero-description"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
        >
          Advanced machine learning technology to assist healthcare professionals
          in detecting and analyzing brain tumors from MRI scans.
        </motion.p>

        {/* Action Buttons */}
        <motion.div
          className="hero-buttons"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
        >
          <motion.button
            className="hero-btn primary"
            onClick={() => navigate("/login")}
            whileHover={{ scale: 1.05, y: -2 }}
            whileTap={{ scale: 0.95 }}
          >
            <LogIn size={20} />
            Login
            <ArrowRight size={18} />
          </motion.button>

          <motion.button
            className="hero-btn secondary"
            onClick={() => navigate("/register")}
            whileHover={{ scale: 1.05, y: -2 }}
            whileTap={{ scale: 0.95 }}
          >
            <UserPlus size={20} />
            Register
            <ArrowRight size={18} />
          </motion.button>

          <motion.button
            className="hero-btn accent"
            onClick={() => navigate("/assistant")}
            whileHover={{ scale: 1.05, y: -2 }}
            whileTap={{ scale: 0.95 }}
          >
            <MessageCircle size={20} />
            AI Assistant
            <ArrowRight size={18} />
          </motion.button>

          <motion.button
            className="hero-btn tertiary"
            onClick={() => navigate("/diabetes")}
            whileHover={{ scale: 1.05, y: -2 }}
            whileTap={{ scale: 0.95 }}
          >
            <Activity size={20} />
            Diabetes & Metabolic
            <ArrowRight size={18} />
          </motion.button>
        </motion.div>
      </motion.section>

      {/* Features Section */}
      <motion.section
        className="home-features"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        viewport={{ once: true }}
        transition={{ duration: 0.6 }}
      >
        <h2 className="section-title">Key Features</h2>
        <div className="features-grid">
          {features.map((feature, index) => {
            const Icon = feature.icon;
            return (
              <motion.div
                key={index}
                className="feature-card"
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: index * 0.1 }}
                whileHover={{ scale: 1.03, y: -5 }}
              >
                <div className="feature-icon">
                  <Icon size={32} />
                </div>
                <h3>{feature.title}</h3>
                <p>{feature.description}</p>
              </motion.div>
            );
          })}
        </div>
      </motion.section>

      {/* Quick Access Section */}
      <motion.section
        className="quick-access"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        viewport={{ once: true }}
        transition={{ duration: 0.6 }}
      >
        <h2 className="section-title">Get Started</h2>
        <div className="access-cards">
          <motion.div
            className="access-card"
            onClick={() => navigate("/login")}
            whileHover={{ scale: 1.05, y: -5 }}
            whileTap={{ scale: 0.95 }}
            initial={{ opacity: 0, x: -20 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
          >
            <div className="access-icon">
              <LogIn size={32} />
            </div>
            <h3>Login</h3>
            <p>Access your account and manage your scans</p>
            <ArrowRight size={20} className="arrow-icon" />
          </motion.div>

          <motion.div
            className="access-card"
            onClick={() => navigate("/register")}
            whileHover={{ scale: 1.05, y: -5 }}
            whileTap={{ scale: 0.95 }}
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
          >
            <div className="access-icon">
              <UserPlus size={32} />
            </div>
            <h3>Register</h3>
            <p>Create a new account to get started</p>
            <ArrowRight size={20} className="arrow-icon" />
          </motion.div>

          <motion.div
            className="access-card"
            onClick={() => navigate("/assistant")}
            whileHover={{ scale: 1.05, y: -5 }}
            whileTap={{ scale: 0.95 }}
            initial={{ opacity: 0, x: 20 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
          >
            <div className="access-icon">
              <MessageCircle size={32} />
            </div>
            <h3>AI Assistant</h3>
            <p>Ask health-related questions instantly</p>
            <ArrowRight size={20} className="arrow-icon" />
          </motion.div>

          <motion.div
            className="access-card"
            onClick={() => navigate("/diabetes")}
            whileHover={{ scale: 1.05, y: -5 }}
            whileTap={{ scale: 0.95 }}
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ delay: 0.1 }}
          >
            <div className="access-icon">
              <Activity size={32} />
            </div>
            <h3>Diabetes & Metabolic</h3>
            <p>Predict diabetes risk and related conditions</p>
            <ArrowRight size={20} className="arrow-icon" />
          </motion.div>
        </div>
      </motion.section>
    </div>
  );
}

