import React, { useState, useRef, useEffect } from 'react';
import { 
  Send, Mic, MicOff, Volume2, Globe, X, MessageCircle, 
  Bot, User, ChevronDown, Loader2, Sparkles
} from 'lucide-react';
import { chatAPI } from '../api/client';
import { useSettingsStore } from '../store/settings';
import { useTranslation } from '../translations';

const LANGUAGES = [
  { code: 'en', name: 'English', native: 'English', voice: 'en-US' },
  { code: 'ta', name: 'Tamil', native: 'தமிழ்', voice: 'ta-IN' },
  { code: 'hi', name: 'Hindi', native: 'हिन्दी', voice: 'hi-IN' },
  { code: 'te', name: 'Telugu', native: 'తెలుగు', voice: 'te-IN' },
  { code: 'kn', name: 'Kannada', native: 'ಕನ್ನಡ', voice: 'kn-IN' },
  { code: 'ml', name: 'Malayalam', native: 'മലയാളം', voice: 'ml-IN' },
];

function TypingIndicator() {
  return (
    <div className="flex items-start gap-3">
      <div className="w-8 h-8 rounded-full bg-green-500/20 flex items-center justify-center flex-shrink-0">
        <Bot size={16} className="text-green-500" />
      </div>
      <div className="bg-[var(--input-bg)] rounded-2xl rounded-tl-sm px-4 py-3">
        <div className="flex gap-1">
          <div className="w-2 h-2 bg-[var(--muted)] rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
          <div className="w-2 h-2 bg-[var(--muted)] rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
          <div className="w-2 h-2 bg-[var(--muted)] rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
        </div>
      </div>
    </div>
  );
}

function Waveform({ active }) {
  return (
    <div className={`waveform ${active ? 'active' : ''}`}>
      <div className="bar" />
      <div className="bar" />
      <div className="bar" />
      <div className="bar" />
      <div className="bar" />
      <div className="bar" />
      <div className="bar" />
      <div className="bar" />
    </div>
  );
}

export default function ChatVoice() {
  const { language } = useSettingsStore();
  const t = useTranslation(language);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [sessionId] = useState(() => `session_${Date.now()}`);
  
  const messagesEndRef = useRef(null);
  const recognitionRef = useRef(null);
  const synthRef = useRef(window.speechSynthesis);

  const QUICK_ACTIONS = [
    { icon: '🌾', label: t.cropRecommend, prompt: t.cropRecommendPrompt },
    { icon: '🦠', label: t.diseaseDetect, prompt: t.diseaseDetectPrompt },
    { icon: '🌤️', label: t.weatherAnalysis, prompt: t.weatherAnalysisPrompt },
    { icon: '💰', label: t.marketPrices, prompt: t.marketPricesPrompt },
  ];

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  useEffect(() => {
    // Reset chat with new language greeting when language changes
    setMessages([{
      id: Date.now(),
      role: 'assistant',
      text: t.chatGreeting,
      timestamp: new Date(),
    }]);

    // Cancel speech when language changes
    synthRef.current?.cancel();
    setIsSpeaking(false);
  }, [language, t.chatGreeting]);

  const handleSend = async (text = input, isVoiceInput = false) => {
    if (!text.trim() || loading) return;
    
    const userMessage = { id: Date.now(), role: 'user', text: text.trim(), timestamp: new Date() };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await chatAPI.sendMessage({
        message: text.trim(),
        language: language,
        session_id: sessionId,
      });

      const botMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        text: response.data.text,
        suggestions: response.data.suggestions || [],
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, botMessage]);
      
      // Auto-speak if it was a voice input
      if (isVoiceInput) {
        speak(response.data.text);
      }
    } catch (error) {
      const errorMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        text: t.chatError,
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const startListening = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert(t.speechNotSupported);
      return;
    }

    const recognition = new SpeechRecognition();
    recognitionRef.current = recognition;
    recognition.lang = LANGUAGES.find(l => l.code === language)?.voice || 'en-US';
    recognition.continuous = false;
    recognition.interimResults = false;

    recognition.onstart = () => {
      setIsListening(true);
      synthRef.current.cancel(); // Stop speaking if we start listening
      setIsSpeaking(false);
    };
    recognition.onend = () => setIsListening(false);
    recognition.onerror = (e) => {
      console.error('Speech recognition error:', e);
      setIsListening(false);
    };
    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      setInput(transcript);
      handleSend(transcript, true);
    };

    recognition.start();
  };

  const stopListening = () => {
    recognitionRef.current?.stop();
    setIsListening(false);
  };

  const speak = (text) => {
    const synth = synthRef.current;
    synth.cancel();

    const cleanText = text.replace(/[*#_`]/g, '');

    const utterance = new SpeechSynthesisUtterance(cleanText);
    utterance.lang = LANGUAGES.find(l => l.code === language)?.voice || 'en-US';
    utterance.rate = 1.0;
    utterance.pitch = 1;

    utterance.onstart = () => setIsSpeaking(true);
    utterance.onend = () => setIsSpeaking(false);
    utterance.onerror = () => setIsSpeaking(false);

    synth.speak(utterance);
  };

  const stopSpeaking = () => {
    synthRef.current.cancel();
    setIsSpeaking(false);
  };

  const handleSuggestionClick = (prompt) => {
    handleSend(prompt);
  };


  return (
    <div className="page-body">
      <div className="page-header" style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h1><MessageCircle size={24} style={{ marginRight: '0.5rem', display: 'inline' }} />{t.aiChatAssistant}</h1>
          <p>{t.multiTurnAdvisor}</p>
        </div>
      </div>

      <div className="chat-container">
        {(isListening || isSpeaking) && (
          <div className="voice-overlay">
            <div className="voice-visualizer">
              <Waveform active={isListening || isSpeaking} />
              <div className="voice-status">
                {isListening ? t.listening : t.assistantSpeaking}
              </div>
              {isSpeaking && (
                <button onClick={stopSpeaking} className="btn btn-red btn-sm" style={{ marginTop: '1rem' }}>
                  <MicOff size={14} /> {t.stopSpeaking}
                </button>
              )}
            </div>
          </div>
        )}

        <div className="chat-messages">
          {messages.map(msg => (
            <div key={msg.id} className={`message ${msg.role}`}>
              <div className="message-avatar">
                {msg.role === 'assistant' ? <Bot size={18} /> : <User size={18} />}
              </div>
              <div className="message-content">
                <div className="message-text">{msg.text}</div>
                
                {msg.role === 'assistant' && msg.text && (
                  <button
                    onClick={() => isSpeaking ? stopSpeaking() : speak(msg.text)}
                    className="voice-btn"
                    title={isSpeaking ? 'Stop' : 'Listen'}
                  >
                    {isSpeaking ? <MicOff size={14} /> : <Volume2 size={14} />}
                  </button>
                )}
                
                {msg.suggestions && msg.suggestions.length > 0 && (
                  <div className="suggestions">
                    {msg.suggestions.map((s, i) => (
                      <button key={i} onClick={() => handleSuggestionClick(s)} className="suggestion-chip">
                        {s}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}
          
          {loading && <TypingIndicator />}
          <div ref={messagesEndRef} />
        </div>

        {messages.length <= 2 && (
          <div className="quick-actions">
            {QUICK_ACTIONS.map((action, i) => (
              <button key={i} onClick={() => handleSuggestionClick(action.prompt)} className="quick-action-btn">
                <span style={{ fontSize: '1.25rem' }}>{action.icon}</span>
                <span>{action.label}</span>
              </button>
            ))}
          </div>
        )}

        <div className="chat-input-area">
          <div className="chat-input-wrapper">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSend()}
              placeholder={t.typeMessage}
              className="chat-input"
            />
            
            <div className="chat-actions">
              <button
                onClick={isListening ? stopListening : startListening}
                className={`mic-btn ${isListening ? 'listening' : ''}`}
                title={isListening ? 'Stop listening' : 'Start voice input'}
              >
                {isListening ? <MicOff size={20} /> : <Mic size={20} />}
                {isListening && <span className="pulse-ring" />}
              </button>
              
              <button
                onClick={() => input.trim() && handleSend()}
                disabled={!input.trim() || loading}
                className="send-btn"
              >
                {loading ? <Loader2 size={20} className="animate-spin" /> : <Send size={20} />}
              </button>
            </div>
          </div>
          
          <div className="chat-footer">
            <span style={{ fontSize: '0.7rem', color: 'var(--muted)' }}>
              {t.chatFooter}
            </span>
          </div>
        </div>
      </div>

      <style>{`
        .chat-container {
          position: relative;
          display: flex;
          flex-direction: column;
          height: calc(100vh - 200px);
          min-height: 500px;
          max-height: 700px;
          background: var(--card);
          border-radius: 1rem;
          border: 1px solid var(--border);
          overflow: hidden;
        }

        .voice-overlay {
          position: absolute;
          inset: 0;
          background: rgba(13, 17, 23, 0.85);
          backdrop-filter: blur(8px);
          z-index: 50;
          display: flex;
          align-items: center;
          justify-content: center;
          animation: fadeIn 0.3s ease;
        }

        @keyframes fadeIn {
          from { opacity: 0; }
          to { opacity: 1; }
        }

        .voice-visualizer {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 2rem;
        }

        .voice-status {
          color: var(--green);
          font-weight: 600;
          font-size: 1.1rem;
          letter-spacing: 0.05em;
        }

        .waveform {
          display: flex;
          align-items: center;
          gap: 6px;
          height: 60px;
        }

        .waveform .bar {
          width: 6px;
          height: 15px;
          background: var(--green);
          border-radius: 3px;
          transition: height 0.2s ease;
        }

        .waveform.active .bar {
          animation: wave 1s infinite ease-in-out;
        }

        .waveform.active .bar:nth-child(1) { animation-delay: 0.0s; height: 30px; }
        .waveform.active .bar:nth-child(2) { animation-delay: 0.1s; height: 50px; }
        .waveform.active .bar:nth-child(3) { animation-delay: 0.2s; height: 40px; }
        .waveform.active .bar:nth-child(4) { animation-delay: 0.3s; height: 60px; }
        .waveform.active .bar:nth-child(5) { animation-delay: 0.4s; height: 45px; }
        .waveform.active .bar:nth-child(6) { animation-delay: 0.5s; height: 55px; }
        .waveform.active .bar:nth-child(7) { animation-delay: 0.6s; height: 35px; }
        .waveform.active .bar:nth-child(8) { animation-delay: 0.7s; height: 25px; }

        @keyframes wave {
          0%, 100% { transform: scaleY(0.5); }
          50% { transform: scaleY(1.5); }
        }

        .chat-messages {
          flex: 1;
          overflow-y: auto;
          padding: 1.5rem;
          display: flex;
          flex-direction: column;
          gap: 1rem;
        }

        .message {
          display: flex;
          gap: 0.75rem;
          max-width: 85%;
        }

        .message.user {
          flex-direction: row-reverse;
          margin-left: auto;
        }

        .message-avatar {
          width: 36px;
          height: 36px;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
        }

        .message.assistant .message-avatar {
          background: rgba(63, 185, 80, 0.15);
          color: var(--green);
        }

        .message.user .message-avatar {
          background: rgba(59, 130, 246, 0.15);
          color: #3b82f6;
        }

        .message-content {
          position: relative;
        }

        .message-text {
          padding: 0.75rem 1rem;
          border-radius: 1rem;
          line-height: 1.5;
          font-size: 0.9rem;
          white-space: pre-wrap;
        }

        .message.assistant .message-text {
          background: var(--input-bg);
          border-radius: 1rem 1rem 1rem 0.25rem;
        }

        .message.user .message-text {
          background: var(--green);
          color: white;
          border-radius: 1rem 1rem 0.25rem 1rem;
        }

        .voice-btn {
          position: absolute;
          top: 0.5rem;
          right: -2.5rem;
          background: var(--input-bg);
          border: 1px solid var(--border);
          border-radius: 50%;
          width: 28px;
          height: 28px;
          display: flex;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          color: var(--text);
          transition: all 0.2s;
        }

        .voice-btn:hover {
          background: var(--green);
          color: white;
        }

        .suggestions {
          display: flex;
          flex-wrap: wrap;
          gap: 0.5rem;
          margin-top: 0.5rem;
        }

        .suggestion-chip {
          background: var(--input-bg);
          border: 1px solid var(--border);
          border-radius: 1rem;
          padding: 0.35rem 0.75rem;
          font-size: 0.75rem;
          cursor: pointer;
          transition: all 0.2s;
          color: var(--text);
        }

        .suggestion-chip:hover {
          background: var(--green);
          color: white;
          border-color: var(--green);
        }

        .quick-actions {
          display: flex;
          gap: 0.75rem;
          padding: 0 1.5rem;
          flex-wrap: wrap;
        }

        .quick-action-btn {
          display: flex;
          align-items: center;
          gap: 0.5rem;
          background: var(--input-bg);
          border: 1px solid var(--border);
          border-radius: 0.75rem;
          padding: 0.5rem 1rem;
          font-size: 0.8rem;
          cursor: pointer;
          transition: all 0.2s;
          color: var(--text);
        }

        .quick-action-btn:hover {
          background: var(--green);
          color: white;
          border-color: var(--green);
        }

        .chat-input-area {
          padding: 1rem 1.5rem;
          border-top: 1px solid var(--border);
          background: var(--card);
        }

        .chat-input-wrapper {
          display: flex;
          align-items: center;
          gap: 0.75rem;
          background: var(--input-bg);
          border: 1px solid var(--border);
          border-radius: 1.5rem;
          padding: 0.5rem 0.5rem 0.5rem 1.25rem;
        }

        .chat-input-wrapper:focus-within {
          border-color: var(--green);
          box-shadow: 0 0 0 3px rgba(63, 185, 80, 0.15);
        }

        .chat-input {
          flex: 1;
          background: transparent;
          border: none;
          outline: none;
          font-size: 0.9rem;
          color: var(--text);
        }

        .chat-input::placeholder {
          color: var(--muted);
        }

        .chat-actions {
          display: flex;
          align-items: center;
          gap: 0.5rem;
        }

        .mic-btn {
          position: relative;
          width: 40px;
          height: 40px;
          border-radius: 50%;
          background: transparent;
          border: none;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          color: var(--muted);
          transition: all 0.2s;
        }

        .mic-btn:hover {
          background: var(--input-bg);
          color: var(--text);
        }

        .mic-btn.listening {
          background: #ef4444;
          color: white;
        }

        .pulse-ring {
          position: absolute;
          width: 100%;
          height: 100%;
          border-radius: 50%;
          background: rgba(239, 68, 68, 0.3);
          animation: pulse 1.5s infinite;
        }

        @keyframes pulse {
          0% { transform: scale(1); opacity: 1; }
          100% { transform: scale(1.5); opacity: 0; }
        }

        .send-btn {
          width: 40px;
          height: 40px;
          border-radius: 50%;
          background: var(--green);
          border: none;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          color: white;
          transition: all 0.2s;
        }

        .send-btn:hover:not(:disabled) {
          transform: scale(1.05);
        }

        .send-btn:disabled {
          opacity: 0.5;
          cursor: not-allowed;
        }

        .chat-footer {
          text-align: center;
          margin-top: 0.5rem;
        }

        @media (max-width: 640px) {
          .chat-container {
            height: calc(100vh - 180px);
            border-radius: 0;
            border: none;
          }
          
          .message {
            max-width: 95%;
          }
          
          .voice-btn {
            position: static;
            margin-top: 0.5rem;
          }
        }
      `}</style>
    </div>
  );
}
