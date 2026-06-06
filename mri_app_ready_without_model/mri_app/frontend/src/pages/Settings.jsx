import React, { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { useAuth } from "../context/AuthContext";
import { getUserData, setUserData } from "../utils/storage";
import {
  Settings as SettingsIcon,
  Bell,
  Shield,
  Palette,
  Moon,
  Sun,
  Globe,
  Save,
} from "lucide-react";

export default function Settings() {
  const { user } = useAuth();
  const [settings, setSettings] = useState({
    notifications: true,
    emailAlerts: true,
    darkMode: false,
    language: "en",
    autoSave: true,
  });

  useEffect(() => {
    // Load user-specific settings
    const userId = user?.id || user?.email;
    const savedSettings = getUserData("settings", userId, {
      notifications: true,
      emailAlerts: true,
      darkMode: false,
      language: "en",
      autoSave: true,
    });
    setSettings(savedSettings);
  }, [user]);

  const handleChange = (key, value) => {
    setSettings({ ...settings, [key]: value });
  };

  const handleSave = () => {
    const userId = user?.id || user?.email;
    setUserData("settings", userId, settings);
    alert("Settings saved successfully!");
  };

  return (
    <div className="settings-page">
      <motion.div
        className="settings-header"
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h1>
          <SettingsIcon size={32} />
          Settings
        </h1>
        <p>Customize your experience</p>
      </motion.div>

      <div className="settings-sections">
        <motion.div
          className="settings-section"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          <h2>
            <Bell size={24} />
            Notifications
          </h2>
          <div className="setting-item">
            <div>
              <label>Enable Notifications</label>
              <p>Receive alerts for scan results</p>
            </div>
            <label className="toggle-switch">
              <input
                type="checkbox"
                checked={settings.notifications}
                onChange={(e) => handleChange("notifications", e.target.checked)}
              />
              <span className="toggle-slider"></span>
            </label>
          </div>
          <div className="setting-item">
            <div>
              <label>Email Alerts</label>
              <p>Get notified via email</p>
            </div>
            <label className="toggle-switch">
              <input
                type="checkbox"
                checked={settings.emailAlerts}
                onChange={(e) => handleChange("emailAlerts", e.target.checked)}
              />
              <span className="toggle-slider"></span>
            </label>
          </div>
        </motion.div>

        <motion.div
          className="settings-section"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
        >
          <h2>
            <Palette size={24} />
            Appearance
          </h2>
          <div className="setting-item">
            <div>
              <label>Dark Mode</label>
              <p>Switch to dark theme</p>
            </div>
            <label className="toggle-switch">
              <input
                type="checkbox"
                checked={settings.darkMode}
                onChange={(e) => handleChange("darkMode", e.target.checked)}
              />
              <span className="toggle-slider"></span>
            </label>
          </div>
        </motion.div>

        <motion.div
          className="settings-section"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
        >
          <h2>
            <Globe size={24} />
            General
          </h2>
          <div className="setting-item">
            <div>
              <label>Language</label>
              <p>Select your preferred language</p>
            </div>
            <select
              value={settings.language}
              onChange={(e) => handleChange("language", e.target.value)}
              className="language-select"
            >
              <option value="en">English</option>
              <option value="es">Spanish</option>
              <option value="fr">French</option>
              <option value="de">German</option>
            </select>
          </div>
          <div className="setting-item">
            <div>
              <label>Auto-save Results</label>
              <p>Automatically save scan results</p>
            </div>
            <label className="toggle-switch">
              <input
                type="checkbox"
                checked={settings.autoSave}
                onChange={(e) => handleChange("autoSave", e.target.checked)}
              />
              <span className="toggle-slider"></span>
            </label>
          </div>
        </motion.div>

        <motion.div
          className="settings-section"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
        >
          <h2>
            <Shield size={24} />
            Privacy & Security
          </h2>
          <div className="setting-item">
            <div>
              <label>Data Encryption</label>
              <p>All your data is encrypted</p>
            </div>
            <span className="status-badge enabled">Enabled</span>
          </div>
        </motion.div>

        <motion.button
          className="save-settings-btn"
          onClick={handleSave}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          <Save size={20} />
          Save Settings
        </motion.button>
      </div>
    </div>
  );
}

