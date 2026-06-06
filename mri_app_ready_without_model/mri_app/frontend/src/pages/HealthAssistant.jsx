import React, { useState, useRef, useEffect } from "react";
import { motion } from "framer-motion";
import { Send, Bot, AlertTriangle } from "lucide-react";
import { askHealthQuestion } from "../api";
import "./HealthAssistant.css";

export default function HealthAssistant() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([
    {
      type: "bot",
      content: "Hello! I'm NEUROHEAL AI Assistant. I can help answer your health-related questions. What would you like to know?",
      timestamp: new Date(),
      steps: null,
    },
  ]);
  const [isLoading, setIsLoading] = useState(false);
  const [isProcessingSteps, setIsProcessingSteps] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    console.log("✅ HealthAssistant component mounted!");
    scrollToBottom();
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!question.trim() || isLoading || isProcessingSteps) return;

    const userQuestion = question.trim();
    setQuestion("");
    
    // Add user message
    const userMessage = {
      type: "user",
      content: userQuestion,
      timestamp: new Date(),
      steps: null,
    };
    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    try {
      const response = await askHealthQuestion(userQuestion);
      
      if (response.is_health_related) {
        // Check if response has steps for step-by-step display
        const steps = response.steps || null;
        const loadingDelay = (response.loading_delay || 2.5) * 1000; // Convert to milliseconds
        const stepDelay = (response.step_delay || 0.8) * 1000;
        
        if (steps && steps.length > 0) {
          // Show loading for specified delay
          await new Promise(resolve => setTimeout(resolve, loadingDelay));
          setIsLoading(false);
          setIsProcessingSteps(true);
          
          // Display response step by step
          await displayStepsGradually(steps, stepDelay, response.response_type === "dangerous");
          
          setIsProcessingSteps(false);
        } else {
          // No steps - display full response after loading delay
          await new Promise(resolve => setTimeout(resolve, loadingDelay));
          setIsLoading(false);
          
          const botMessage = {
            type: "bot",
            content: response.response,
            timestamp: new Date(),
            steps: null,
          };
          setMessages((prev) => [...prev, botMessage]);
        }
      } else {
        // Warning for non-health questions
        setIsLoading(false);
        const warningMessage = {
          type: "warning",
          content: response.warning,
          timestamp: new Date(),
          steps: null,
        };
        setMessages((prev) => [...prev, warningMessage]);
      }
    } catch (error) {
      console.error("Error in handleSubmit:", error);
      setIsLoading(false);
      setIsProcessingSteps(false);
      const errorMessage = {
        type: "error",
        content: `Sorry, I encountered an error: ${error.message}. Please try again.`,
        timestamp: new Date(),
        steps: null,
      };
      setMessages((prev) => [...prev, errorMessage]);
    }
  };

  const displayStepsGradually = async (steps, stepDelay, isDangerous = false) => {
    // Create initial message with first step
    let currentContent = steps[0];
    let messageIndex = messages.length; // Index where we'll add the message
    
    const botMessage = {
      type: isDangerous ? "warning" : "bot",
      content: currentContent,
      timestamp: new Date(),
      steps: steps,
      currentStepIndex: 0,
    };
    
    setMessages((prev) => {
      messageIndex = prev.length;
      return [...prev, botMessage];
    });
    
    // Add remaining steps one by one
    for (let i = 1; i < steps.length; i++) {
      await new Promise(resolve => setTimeout(resolve, stepDelay));
      
      const stepContent = steps[i];
      
      // Update the message with accumulated content
      setMessages((prev) => {
        const updated = [...prev];
        if (updated[messageIndex]) {
          updated[messageIndex] = {
            ...updated[messageIndex],
            content: prev[messageIndex].content + "\n\n" + stepContent,
            currentStepIndex: i,
          };
        }
        return updated;
      });
      
      scrollToBottom();
    }
  };

  const formatMessage = (content) => {
    if (!content) return null;
    
    // Split by newlines and format
    const lines = content.split('\n');
    
    return lines.map((line, lineIndex) => {
      // Check for empty lines
      if (!line.trim()) {
        return <br key={lineIndex} />;
      }
      
      // Check for bold text (markdown style)
      const parts = line.split(/(\*\*.*?\*\*)/);
      
      return (
        <div key={lineIndex} style={{ marginBottom: line.trim() ? '0.5rem' : '0' }}>
          {parts.map((part, partIndex) => {
            if (part.startsWith('**') && part.endsWith('**')) {
              return (
                <strong key={partIndex} style={{ color: '#2563eb' }}>
                  {part.slice(2, -2)}
                </strong>
              );
            }
            return <span key={partIndex}>{part}</span>;
          })}
        </div>
      );
    });
  };

  return (
    <div className="health-assistant-page" style={{ minHeight: "100vh", padding: "2rem" }}>
      <div className="assistant-header">
        <div className="header-content">
          <div className="header-icon">
            <Bot size={32} />
          </div>
          <div>
            <h1>NEUROHEAL AI Assistant</h1>
            <p>Ask me any health-related questions</p>
          </div>
        </div>
      </div>

      <div className="chat-container">
        <div className="messages-area">
          {messages.map((message, index) => (
            <motion.div
              key={index}
              className={`message ${message.type}`}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3 }}
            >
              {message.type === "bot" && (
                <div className="message-avatar bot-avatar">
                  <Bot size={20} />
                </div>
              )}
              {message.type === "warning" && (
                <div className="message-avatar warning-avatar">
                  <AlertTriangle size={20} />
                </div>
              )}
              {message.type === "error" && (
                <div className="message-avatar warning-avatar">
                  <AlertTriangle size={20} />
                </div>
              )}
              {message.type === "user" && (
                <div className="message-avatar user-avatar">
                  <span>You</span>
                </div>
              )}
              <div className="message-content">
                <div className="message-text">
                  {formatMessage(message.content)}
                  {message.steps && isProcessingSteps && index === messages.length - 1 && (
                    <span className="typing-cursor">|</span>
                  )}
                </div>
                <div className="message-time">
                  {message.timestamp.toLocaleTimeString([], {
                    hour: "2-digit",
                    minute: "2-digit",
                  })}
                </div>
              </div>
            </motion.div>
          ))}
          
          {(isLoading || isProcessingSteps) && (
            <motion.div
              className="message bot"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
            >
              <div className="message-avatar bot-avatar">
                <Bot size={20} />
              </div>
              <div className="message-content">
                <div className="typing-indicator">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
                {isProcessingSteps && (
                  <div style={{ marginTop: "0.5rem", fontSize: "0.875rem", color: "#6b7280" }}>
                    Processing response...
                  </div>
                )}
              </div>
            </motion.div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form onSubmit={handleSubmit} className="chat-input-form">
          <div className="input-container">
            <input
              type="text"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask a health-related question..."
              className="chat-input"
              disabled={isLoading || isProcessingSteps}
            />
            <button
              type="submit"
              className="send-button"
              disabled={!question.trim() || isLoading || isProcessingSteps}
              aria-label="Send message"
              title="Send message"
            >
              <Send size={20} />
            </button>
          </div>
          <p className="input-hint">
            💡 Tip: Ask questions about symptoms, conditions, treatments, or general health information
          </p>
        </form>
      </div>

      <div className="disclaimer-box">
        <AlertTriangle size={20} />
        <p>
          <strong>Medical Disclaimer:</strong> The information provided by NEUROHEAL AI Assistant 
          is for educational purposes only and should not replace professional medical advice, 
          diagnosis, or treatment. Always consult with a qualified healthcare provider for 
          personalized medical guidance.
        </p>
      </div>
    </div>
  );
}
