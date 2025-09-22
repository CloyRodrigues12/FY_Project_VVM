import React, { useState, useRef, useEffect } from "react";
import "./Chatbot.css";

const ChatbotPage = () => {
  const [messages, setMessages] = useState([
    {
      sender: "bot",
      text: "Hello! As the VVM AI Assistant, I can provide insights into student demographics, fee collections, and more. How can I assist you today?",
    },
  ]);
  const [inputValue, setInputValue] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const suggestedPrompts = [
    "How many students are there in total?",
    "Show fee defaulters",
    "What is the gender distribution?",
    "Revenue by course",
  ];

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(scrollToBottom, [messages, isLoading]);

  const handleSendMessage = async (query) => {
    if (query.trim() === "" || isLoading) return;

    const userMessage = { sender: "user", text: query };
    setMessages((prevMessages) => [...prevMessages, userMessage]);
    if (inputValue) setInputValue("");
    setIsLoading(true);

    try {
      const token = localStorage.getItem("token");
      const response = await fetch("http://localhost:5000/api/chatbot", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "x-access-token": token,
        },
        body: JSON.stringify({ query }),
      });

      if (!response.ok) {
        throw new Error("Network response was not ok");
      }

      const data = await response.json();
      const botMessage = { sender: "bot", ...data };
      setMessages((prevMessages) => [...prevMessages, botMessage]);
    } catch (error) {
      const errorMessage = {
        sender: "bot",
        text: "Sorry, an error occurred. Please check the console or try again later.",
      };
      setMessages((prevMessages) => [...prevMessages, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleFormSubmit = (e) => {
    e.preventDefault();
    handleSendMessage(inputValue);
  };

  const handlePromptClick = (prompt) => {
    handleSendMessage(prompt);
  };

  return (
    <div className="chatbot-page-container">
      <div className="chatbot-header">
        <div className="header-content">
          <h1>VVM AI Assistant</h1>
          <p>Your intelligent assistant for academic and financial data.</p>
        </div>
      </div>
      <div className="chatbot-messages-container">
        {messages.map((msg, index) => (
          <div key={index} className={`message-bubble ${msg.sender}`}>
            <p>{msg.text}</p>
          </div>
        ))}
        {isLoading && (
          <div className="message-bubble bot typing-indicator">
            <span></span>
            <span></span>
            <span></span>
          </div>
        )}
        {messages.length <= 1 && !isLoading && (
          <div className="suggested-prompts">
            {suggestedPrompts.map((prompt, i) => (
              <button
                key={i}
                className="prompt-button"
                onClick={() => handlePromptClick(prompt)}
              >
                {prompt}
              </button>
            ))}
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>
      <form className="chatbot-input-area" onSubmit={handleFormSubmit}>
        <input
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          placeholder="Ask a question, e.g., 'How many students are from Goa?'"
          disabled={isLoading}
        />
        <button type="submit" disabled={isLoading}>
          <svg
            xmlns="http://www.w3.org/2000/svg"
            width="24"
            height="24"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <line x1="22" y1="2" x2="11" y2="13"></line>
            <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
          </svg>
        </button>
      </form>
    </div>
  );
};

export default ChatbotPage;
