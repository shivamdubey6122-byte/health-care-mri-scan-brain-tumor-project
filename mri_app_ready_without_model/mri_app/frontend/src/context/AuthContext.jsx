import React, { createContext, useContext, useState, useEffect } from "react";
import { clearUserData } from "../utils/storage";

const AuthContext = createContext();

export function useAuth() {
  return useContext(AuthContext);
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [previousUserId, setPreviousUserId] = useState(null);

  useEffect(() => {
    // Check if user is logged in
    const savedUser = localStorage.getItem("user");
    if (savedUser) {
      try {
        const userData = JSON.parse(savedUser);
        setUser(userData);
        setPreviousUserId(userData.id || userData.email);
        console.log("✅ User loaded from localStorage:", userData);
      } catch (error) {
        console.error("❌ Error parsing user data:", error);
        localStorage.removeItem("user");
      }
    } else {
      console.log("ℹ️ No user found in localStorage");
    }
    setLoading(false);
  }, []);

  const login = (userData) => {
    const userId = userData.id || userData.email;
    
    // If switching users, clear old user's data from memory
    // (Note: We keep old data in localStorage but don't load it)
    if (previousUserId && previousUserId !== userId) {
      console.log(`🔄 Switching from user ${previousUserId} to ${userId}`);
      console.log("ℹ️ Old user's data remains in localStorage but won't be accessed");
    }
    
    setUser(userData);
    setPreviousUserId(userId);
    localStorage.setItem("user", JSON.stringify(userData));
    console.log("✅ User logged in:", userData.email || userData.name);
  };

  const logout = () => {
    const userId = user?.id || user?.email;
    setUser(null);
    setPreviousUserId(null);
    localStorage.removeItem("user");
    
    // Optionally clear user data on logout (uncomment if needed)
    // if (userId) {
    //   clearUserData(userId);
    // }
  };

  const value = {
    user,
    login,
    logout,
    loading,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

