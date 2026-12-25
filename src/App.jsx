
import { useState } from "react";
import { loginCustomer, sendMessage } from "./services/api";
import {
  MessageCircle,
  Send,
  ShoppingBag,
  LogOut,
  Bot,
  User,
  Sparkles,
  Package,
} from "lucide-react";
import "./App.css";

function App() {
  const [token, setToken] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loginError, setLoginError] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Hi! I'm Ava, your AI shopping assistant. How can I help you today?",
    },
  ]);

  async function handleLogin(e) {
    e.preventDefault();
    setLoginError("");

    try {
      const accessToken = await loginCustomer(email, password);
      setToken(accessToken);
    } catch (error) {
      setLoginError(error.message);
    }
  }

  async function handleSend(e) {
    e.preventDefault();
    const text = message.trim();

    if (!text || loading) return;

    setMessages((prev) => [...prev, { role: "user", text }]);
    setMessage("");
    setLoading(true);

    try {
      const reply = await sendMessage(text, token);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: reply },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: `Sorry, something went wrong: ${error.message}` },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function handleLogout() {
    setToken("");
    setMessages([
      {
        role: "assistant",
        text: "Hi! I'm Ava, your AI shopping assistant. How can I help you today?",
      },
    ]);
  }

  if (!token) {
    return (
      <div className="login-page">
        <form className="login-card" onSubmit={handleLogin}>
          <div className="brand-icon"><Bot size={30} /></div>
          <h1>Welcome to Ava</h1>
          <p>Your AI-powered shopping support assistant</p>

          <label>Email address</label>
          <input
            type="email"
            placeholder="Enter your customer email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />

          <label>Password</label>
          <input
            type="password"
            placeholder="Enter your password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />

          {loginError && <div className="error">{loginError}</div>}

          <button className="login-button" type="submit">
            Sign in to Ava
          </button>

          <span className="login-note">Demo customer login</span>
        </form>
      </div>
    );
  }

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="sidebar-brand">
          <div className="brand-icon small"><Bot size={23} /></div>
          <div>
            <h2>Ava</h2>
            <span>AI Support Agent</span>
          </div>
        </div>

        <button className="new-chat">
          <MessageCircle size={18} /> New conversation
        </button>

        <div className="sidebar-section">YOUR ASSISTANT</div>
        <div className="sidebar-item active">
          <MessageCircle size={17} /> Customer support
        </div>
        <div className="sidebar-item">
          <Package size={17} /> Order assistance
        </div>

        <div className="sidebar-bottom">
          <div className="online-dot" />
          <span>AI assistant online</span>
          <button className="logout" onClick={handleLogout} title="Log out">
            <LogOut size={18} />
          </button>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div>
            <h3>Customer Support</h3>
            <span>Ask Ava anything about your orders</span>
          </div>
          <div className="topbar-status">
            <span className="online-dot" /> Online
          </div>
        </header>

        <section className="chat-area">
          <div className="welcome-heading">
            <div className="welcome-icon"><Sparkles size={25} /></div>
            <h1>How can I help you today?</h1>
            <p>Track orders, request cancellations, returns and refunds.</p>
          </div>

          <div className="messages">
            {messages.map((item, index) => (
              <div className={`message-row ${item.role}`} key={index}>
                <div className="avatar">
                  {item.role === "assistant" ? <Bot size={19} /> : <User size={19} />}
                </div>
                <div className="message-content">
                  <span className="sender">
                    {item.role === "assistant" ? "Ava" : "You"}
                  </span>
                  <div className="message-bubble">{item.text}</div>
                </div>
              </div>
            ))}
            {loading && (
              <div className="typing">Ava is thinking...</div>
            )}
          </div>

          <div className="chat-bottom">
            <div className="suggestions">
              <button onClick={() => setMessage("Where is my order?")}>
                <ShoppingBag size={15} /> Track my order
              </button>
              <button onClick={() => setMessage("I want to request a return.")}>
                Request a return
              </button>
            </div>

            <form className="chat-input" onSubmit={handleSend}>
              <input
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                placeholder="Message Ava..."
                disabled={loading}
              />
              <button type="submit" disabled={loading || !message.trim()}>
                <Send size={19} />
              </button>
            </form>
            <p className="disclaimer">
              Ava can make mistakes. Please verify important order details.
            </p>
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;
