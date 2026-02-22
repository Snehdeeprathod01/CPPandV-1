import React, { useState, useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import { sendChatMessage } from '../services/api';

const WELCOME_MESSAGE = {
    role: 'assistant',
    content: `## 🤖 CrimeWatch AI Assistant

Welcome to the Command Chatbot. I can help you with:

- 🚔 **Patrol Deployment** — "Where should I deploy patrols tonight?"
- 📈 **Trend Analysis** — "What is the trend for theft in Sector 4?"
- 📍 **Sector Reports** — "Give me a breakdown of Sector 3"
- 🔮 **Predictions** — "What are the current hotspot predictions?"
- 📊 **Summary** — "Give me a status report"

Type your question below to get started.`,
    suggestions: [
        'Where should I deploy patrols tonight?',
        'What are the crime trends this week?',
        'Show me a sector breakdown',
        'What are the current predictions?',
    ],
};

export default function CommandChatbot() {
    const [messages, setMessages] = useState([WELCOME_MESSAGE]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const messagesEndRef = useRef(null);
    const inputRef = useRef(null);

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages]);

    const handleSend = async (text = null) => {
        const messageText = text || input.trim();
        if (!messageText || isLoading) return;

        // Add user message
        const userMsg = { role: 'user', content: messageText };
        setMessages(prev => [...prev, userMsg]);
        setInput('');
        setIsLoading(true);

        try {
            // Build conversation history (excluding welcome message)
            const history = messages
                .filter(m => m !== WELCOME_MESSAGE)
                .map(m => ({ role: m.role, content: m.content }));

            const response = await sendChatMessage(messageText, history);

            const assistantMsg = {
                role: 'assistant',
                content: response.reply,
                suggestions: response.suggestions,
                context: response.context_used,
            };

            setMessages(prev => [...prev, assistantMsg]);
        } catch (error) {
            // Offline fallback
            const errorMsg = {
                role: 'assistant',
                content: `⚠️ **Connection Issue**\n\nI couldn't reach the backend server. Please ensure:\n1. The backend is running on \`http://localhost:8000\`\n2. MongoDB is active\n\nError: ${error.message}`,
                suggestions: ['Retry my question', 'Show system status'],
            };
            setMessages(prev => [...prev, errorMsg]);
        }

        setIsLoading(false);
        inputRef.current?.focus();
    };

    const handleKeyPress = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSend();
        }
    };

    const handleSuggestionClick = (suggestion) => {
        handleSend(suggestion);
    };

    return (
        <div className="chatbot-container">
            <div className="chat-messages">
                {messages.map((msg, idx) => (
                    <div key={idx} className={`chat-message ${msg.role}`}>
                        {msg.role === 'assistant' && (
                            <div className="chat-message-header">
                                🤖 CrimeWatch AI
                            </div>
                        )}
                        {msg.role === 'user' && (
                            <div className="chat-message-header">
                                👤 You
                            </div>
                        )}
                        <div className="chat-message-content">
                            <ReactMarkdown>{msg.content}</ReactMarkdown>
                        </div>

                        {msg.suggestions && msg.suggestions.length > 0 && (
                            <div className="chat-suggestions">
                                {msg.suggestions.map((sug, si) => (
                                    <button
                                        key={si}
                                        className="chat-suggestion"
                                        onClick={() => handleSuggestionClick(sug)}
                                    >
                                        {sug}
                                    </button>
                                ))}
                            </div>
                        )}
                    </div>
                ))}

                {isLoading && (
                    <div className="chat-message assistant">
                        <div className="chat-message-header">🤖 CrimeWatch AI</div>
                        <div className="typing-indicator">
                            <div className="typing-dot"></div>
                            <div className="typing-dot"></div>
                            <div className="typing-dot"></div>
                        </div>
                    </div>
                )}

                <div ref={messagesEndRef} />
            </div>

            <div className="chat-input-area">
                <div className="chat-input-wrapper">
                    <input
                        ref={inputRef}
                        className="chat-input"
                        type="text"
                        placeholder="Ask about crime patterns, patrols, trends..."
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyDown={handleKeyPress}
                        disabled={isLoading}
                    />
                    <button
                        className="chat-send-btn"
                        onClick={() => handleSend()}
                        disabled={!input.trim() || isLoading}
                        title="Send message"
                    >
                        ➤
                    </button>
                </div>
            </div>
        </div>
    );
}
