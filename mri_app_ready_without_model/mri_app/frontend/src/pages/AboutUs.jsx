import React from "react";
import { motion } from "framer-motion";
import { useNavigate } from "react-router-dom";
import {
  Brain,
  Target,
  Users,
  Award,
  Heart,
  Shield,
  Zap,
  ArrowLeft,
  Mail,
  Phone,
  MapPin,
} from "lucide-react";

export default function AboutUs() {
  const navigate = useNavigate();

  const features = [
    {
      icon: Brain,
      title: "AI-Powered Detection",
      description: "Advanced machine learning algorithms for accurate brain tumor detection",
    },
    {
      icon: Zap,
      title: "Fast Analysis",
      description: "Get results in seconds with our optimized processing system",
    },
    {
      icon: Shield,
      title: "Secure & Private",
      description: "Your medical data is encrypted and stored securely",
    },
    {
      icon: Users,
      title: "Expert Network",
      description: "Connect with qualified neurologists and healthcare professionals",
    },
    {
      icon: Heart,
      title: "Patient Care",
      description: "Comprehensive care management and follow-up recommendations",
    },
    {
      icon: Award,
      title: "Accurate Results",
      description: "98.45% accuracy rate in tumor detection",
    },
  ];


  const stats = [
    { number: "98.45%", label: "Accuracy Rate" },
    { number: "24/7", label: "Support Available" },
  ];

  return (
    <div className="about-page">
      <motion.button
        className="back-button"
        onClick={() => navigate(-1)}
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
      >
        <ArrowLeft size={20} />
        Back
      </motion.button>

      {/* Hero Section */}
      <motion.section
        className="about-hero"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
      >
        <div className="hero-content">
          <motion.div
            className="hero-logo"
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ delay: 0.2, type: "spring" }}
          >
            <Brain size={80} />
          </motion.div>
          <h1>NEUROHEAL</h1>
          <p className="hero-tagline">
            Revolutionizing Brain Tumor Detection with Artificial Intelligence
          </p>
          <p className="hero-description">
            NEUROHEAL is a cutting-edge medical technology platform that leverages
            advanced machine learning algorithms to assist healthcare professionals in
            detecting and analyzing brain tumors from MRI scans. Our mission is to make
            early detection accessible, accurate, and efficient.
          </p>
        </div>
      </motion.section>

      {/* Mission & Vision */}
      <motion.section
        className="mission-section"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        viewport={{ once: true }}
        transition={{ duration: 0.6 }}
      >
        <div className="mission-grid">
          <motion.div
            className="mission-card"
            whileHover={{ scale: 1.02, y: -5 }}
            transition={{ type: "spring", stiffness: 300 }}
          >
            <Target size={40} />
            <h2>Our Mission</h2>
            <p>
              To revolutionize brain tumor detection by providing healthcare professionals
              with AI-powered tools that enhance diagnostic accuracy, reduce analysis time,
              and improve patient outcomes through early detection and intervention.
            </p>
          </motion.div>

          <motion.div
            className="mission-card"
            whileHover={{ scale: 1.02, y: -5 }}
            transition={{ type: "spring", stiffness: 300 }}
          >
            <Brain size={40} />
            <h2>Our Vision</h2>
            <p>
              To become the global leader in AI-powered medical imaging, making advanced
              diagnostic tools accessible to healthcare facilities worldwide, ultimately
              saving lives through early detection and improved treatment planning.
            </p>
          </motion.div>
        </div>
      </motion.section>

      {/* Statistics */}
      <motion.section
        className="stats-section"
        initial={{ opacity: 0, y: 20 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true }}
        transition={{ duration: 0.6 }}
      >
        <h2 className="section-title">Our Impact</h2>
        <div className="stats-grid">
          {stats.map((stat, index) => (
            <motion.div
              key={index}
              className="stat-card"
              initial={{ opacity: 0, scale: 0.8 }}
              whileInView={{ opacity: 1, scale: 1 }}
              viewport={{ once: true }}
              transition={{ delay: index * 0.1 }}
              whileHover={{ scale: 1.05 }}
            >
              <div className="stat-number">{stat.number}</div>
              <div className="stat-label">{stat.label}</div>
            </motion.div>
          ))}
        </div>
      </motion.section>

      {/* Features */}
      <motion.section
        className="features-section"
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

      {/* Technology */}
      <motion.section
        className="tech-section"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        viewport={{ once: true }}
        transition={{ duration: 0.6 }}
      >
        <h2 className="section-title">Our Technology</h2>
        <div className="tech-content">
          <motion.div
            className="tech-card"
            initial={{ x: -50, opacity: 0 }}
            whileInView={{ x: 0, opacity: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
          >
            <h3>Deep Learning Architecture</h3>
            <p>
              Our system uses state-of-the-art convolutional neural networks (CNNs)
              trained on thousands of brain MRI scans. The model achieves 98.45% accuracy
              in binary classification (tumor vs. no tumor).
            </p>
            <ul>
              <li>3-layer CNN architecture with dropout regularization</li>
              <li>Data augmentation for improved generalization</li>
              <li>Transfer learning from medical imaging datasets</li>
              <li>Real-time inference with optimized preprocessing</li>
            </ul>
          </motion.div>

          <motion.div
            className="tech-card"
            initial={{ x: 50, opacity: 0 }}
            whileInView={{ x: 0, opacity: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
          >
            <h3>Medical Imaging Support</h3>
            <p>
              NEUROHEAL supports multiple medical imaging formats to ensure
              compatibility with various hospital systems and imaging equipment.
            </p>
            <ul>
              <li>DICOM (.dcm) - Standard medical imaging format</li>
              <li>NIfTI (.nii, .nii.gz) - Neuroimaging format</li>
              <li>Standard image formats (JPG, PNG)</li>
              <li>Automatic format detection and conversion</li>
            </ul>
          </motion.div>
        </div>
      </motion.section>

      {/* Contact */}
      <motion.section
        className="contact-section"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        viewport={{ once: true }}
        transition={{ duration: 0.6 }}
      >
        <h2 className="section-title">Get In Touch</h2>
        <div className="contact-grid">
          <motion.div
            className="contact-item"
            whileHover={{ scale: 1.05 }}
          >
            <Mail size={24} />
            <h3>Email</h3>
            <p>support@neuroheal.com</p>
            <p>info@neuroheal.com</p>
          </motion.div>
          <motion.div
            className="contact-item"
            whileHover={{ scale: 1.05 }}
          >
            <Phone size={24} />
            <h3>Phone</h3>
            <p>+1 (555) 123-4567</p>
            <p>24/7 Support Line</p>
          </motion.div>
          <motion.div
            className="contact-item"
            whileHover={{ scale: 1.05 }}
          >
            <MapPin size={24} />
            <h3>Address</h3>
            <p>Vishwakarma Institute of Technology</p>
            <p>Pune, Maharashtra</p>
          </motion.div>
        </div>
      </motion.section>

      {/* Disclaimer */}
      <motion.section
        className="disclaimer-section"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        viewport={{ once: true }}
      >
        <div className="disclaimer-box">
          <Shield size={32} />
          <h3>Medical Disclaimer</h3>
          <p>
            NEUROHEAL is a diagnostic assistance tool and should not replace
            professional medical judgment. All results should be reviewed and confirmed
            by qualified healthcare professionals. This tool is intended to support, not
            replace, the relationship between patients and their healthcare providers.
          </p>
        </div>
      </motion.section>
    </div>
  );
}

