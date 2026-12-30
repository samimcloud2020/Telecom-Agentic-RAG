import React, {
  useState,
  useEffect,
  useRef
} from "react";

import { createRoot } from "react-dom/client";

import {
  Bot,
  Send,
  Plus,
  Brain,
  History,
  Trash2,
  LogOut,
  FileText,
  User,
  Menu,
  X,
  LoaderCircle,
  Bookmark,
  RotateCcw,
  Wifi,
  ShieldCheck
} from "lucide-react";


const API = "/api/v1";

const suggestions = [
  "My internet is not working",
  "Why is my LOS light blinking red?",
  "How do I troubleshoot my router?",
  "How do I restart my ONT?"
];


function App() {

  const [token, setToken] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const [session, setSession] = useState("");
  const [messages, setMessages] = useState([]);
  const [query, setQuery] = useState("");

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [sidebar, setSidebar] = useState(false);

  const [modal, setModal] = useState(null);

  const bottom = useRef(null);
  const input = useRef(null);


  useEffect(() => {
    bottom.current?.scrollIntoView({
      behavior: "smooth"
    });
  }, [messages, busy]);


  function logout() {

    setToken("");
    setPassword("");
    setSession("");
    setMessages([]);
    setQuery("");
    setModal(null);
    setError("");
    setSidebar(false);
  }


  async function api(
    path,
    method = "GET",
    body = null,
    auth = token
  ) {

    const headers = {
      "Content-Type": "application/json"
    };

    if (auth) {
      headers.Authorization = `Bearer ${auth}`;
    }

    const response = await fetch(API + path, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {

      if (response.status === 401 && auth) {

        logout();

        throw new Error(
          "Session expired. Please sign in again."
        );
      }

      throw new Error(
        typeof data.detail === "string"
          ? data.detail
          : `Request failed (${response.status})`
      );
    }

    return data;
  }


  async function execute(action) {

    if (busy) return;

    setBusy(true);
    setError("");

    try {

      await action();

    } catch (e) {

      setError(e.message);

    } finally {

      setBusy(false);
    }
  }


  function login(e) {

    e.preventDefault();

    execute(async () => {

      const data = await api(
        "/auth/login",
        "POST",
        {
          username: username.trim(),
          password
        },
        ""
      );

      const id = sessionStorage.getItem(
        "samimai-session:" + username.trim().toLowerCase()
      );

      let current = id;
      let oldMessages = [];

      if (current) {

        const history = await api(
          `/history/${current}`,
          "GET",
          null,
          data.access_token
        );

        oldMessages = history.history.flatMap(turn => [
          {
            role: "user",
            text: turn.user
          },
          {
            role: "assistant",
            text: turn.assistant
          }
        ]);

      } else {

        const created = await api(
          "/session",
          "POST",
          null,
          data.access_token
        );

        current = created.session_id;
      }

      sessionStorage.setItem(
        "samimai-session:" + username.trim().toLowerCase(),
        current
      );

      setSession(current);
      setMessages(oldMessages);
      setToken(data.access_token);
      setPassword("");
    });
  }


  function newChat() {

    execute(async () => {

      const data = await api("/session", "POST");

      setSession(data.session_id);

      sessionStorage.setItem(
        "samimai-session:" + username.trim().toLowerCase(),
        data.session_id
      );

      setMessages([]);
      setQuery("");
      setSidebar(false);
    });
  }


  function send(text = query, resume = false) {

    if (!text.trim() || busy) return;

    const question = text.trim();

    setQuery("");

    setMessages(old => [
      ...old,
      {
        role: "user",
        text: question
      }
    ]);

    setSidebar(false);

    execute(async () => {

      const result = await api(
        "/chat",
        "POST",
        {
          session_id: session,
          query: question,
          resume
        }
      );

      setMessages(old => [
        ...old,
        {
          role: "assistant",
          text: result.answer,
          sources: result.sources,
          latency: result.latency,
          memory: result.memory_used
        }
      ]);
    });
  }


  function clearChat() {

    if (!window.confirm("Clear current conversation?")) {
      return;
    }

    execute(async () => {

      await api(`/history/${session}`, "DELETE");

      setMessages([]);
      setSidebar(false);
    });
  }


  function rememberChat() {

    execute(async () => {

      const data = await api(
        "/memory/preview",
        "POST",
        { session_id: session }
      );

      setModal({
        type: "preview",
        title: "Remember this conversation?",
        ...data
      });

      setSidebar(false);
    });
  }


  function saveMemory() {

    execute(async () => {

      await api(
        "/memory/save",
        "POST",
        {
          session_id: session,
          preview_id: modal.preview_id
        }
      );

      setModal({
        title: "Memory saved",
        message: "You can resume this issue in a future session."
      });
    });
  }


  function showMemories() {

    execute(async () => {

      const data = await api("/memory");

      setModal({
        type: "memories",
        title: "Saved memories",
        memories: data.memories
      });

      setSidebar(false);
    });
  }


  function deleteMemories() {

    if (!window.confirm("Delete all saved memories?")) {
      return;
    }

    execute(async () => {

      await api("/memory", "DELETE");

      setModal({
        title: "Memories deleted",
        message: "Your saved long-term memories were removed."
      });
    });
  }


  if (!token) {

    return (
      <div className="login-page">

        <form className="login-card" onSubmit={login}>

          <div className="brand-icon">
            <Bot size={32} />
          </div>

          <h1>SamimAI</h1>

          <p className="subtitle">
            Intelligent FTTH Support
          </p>

          <label>Username</label>

          <input
            value={username}
            onChange={e => setUsername(e.target.value)}
            placeholder="Enter your username"
            autoComplete="username"
            required
          />

          <label>Password</label>

          <input
            type="password"
            value={password}
            onChange={e => setPassword(e.target.value)}
            placeholder="Enter your password"
            autoComplete="current-password"
            required
          />

          {error && <div className="error">{error}</div>}

          <button className="primary" disabled={busy}>
            {busy ? "Signing in..." : "Sign in"}
          </button>

          <div className="secure">
            <ShieldCheck size={16} />
            Secure access
          </div>

        </form>

      </div>
    );
  }


  return (
    <div className="app">

      {sidebar &&
        <div
          className="overlay"
          onClick={() => setSidebar(false)}
        />
      }

      <aside className={sidebar ? "sidebar open" : "sidebar"}>

        <div className="brand">
          <Bot size={29} />
          <strong>SamimAI</strong>
        </div>

        <div className="brand-sub">
          FTTH SUPPORT
        </div>

        <button
          className="new-chat"
          onClick={newChat}
          disabled={busy}
        >
          <Plus size={19} />
          New conversation
        </button>

        <div className="nav-label">MEMORY</div>

        <button onClick={rememberChat} disabled={busy}>
          <Bookmark size={18} />
          Remember conversation
        </button>

        <button onClick={showMemories} disabled={busy}>
          <Brain size={18} />
          Saved memories
        </button>

        <button
          disabled={busy}
          onClick={() =>
            send("Continue my previous issue", true)
          }
        >
          <History size={18} />
          Resume previous issue
        </button>

        <div className="nav-label">CONVERSATION</div>

        <button onClick={clearChat} disabled={busy}>
          <Trash2 size={18} />
          Clear chat
        </button>

        <div className="sidebar-bottom">

          <div className="profile">
            <User size={20} />
            {username}
          </div>

          <button onClick={logout} disabled={busy}>
            <LogOut size={18} />
            Sign out
          </button>

        </div>

      </aside>


      <main>

        <header>

          <button
            className="menu"
            aria-label="Open navigation"
            onClick={() => setSidebar(true)}
          >
            <Menu />
          </button>

          <div>
            <h2>FTTH Assistant</h2>
            <small>Technical Support</small>
          </div>

          <div className="online">
            <span />
            Connected
          </div>

        </header>


        <section className="messages">

          {messages.length === 0 && !busy &&

            <div className="welcome">

              <div className="welcome-icon">
                <Wifi size={36} />
              </div>

              <h1>How can I help you today?</h1>

              <p>
                Ask about your internet connection,
                router or FTTH service.
              </p>

              <div className="suggestions">

                {suggestions.map(item => (

                  <button
                    key={item}
                    onClick={() => send(item)}
                  >
                    {item}
                  </button>

                ))}

              </div>

            </div>
          }


          {messages.map((message, index) => (

            <div
              className={`message ${message.role}`}
              key={index}
            >

              <div className="avatar">

                {message.role === "user"
                  ? <User size={20} />
                  : <Bot size={21} />
                }

              </div>

              <div className="bubble">

                <div className="message-text">
                  {message.text}
                </div>

                {message.sources?.length > 0 &&

                  <div className="sources">

                    {message.sources.map(source => (

                      <div
                        className="source"
                        key={source.citation}
                      >
                        <FileText size={14} />
                        [{source.citation}] {source.source}
                      </div>

                    ))}

                  </div>
                }

                {message.latency !== undefined &&

                  <div className="response-info">

                    {message.latency}s

                    {message.memory &&
                      " · Previous issue recalled"
                    }

                  </div>
                }

              </div>

            </div>

          ))}


          {busy &&

            <div className="thinking">

              <LoaderCircle
                className="spin"
                size={20}
              />

              Processing your request...

            </div>

          }

          {error &&

            <div className="error">
              {error}
            </div>

          }

          <div ref={bottom} />

        </section>


        <footer>

          <div className="composer">

            <textarea
              ref={input}
              rows={1}
              value={query}
              maxLength={2000}
              placeholder="Ask a question..."
              onChange={e => setQuery(e.target.value)}
              onKeyDown={e => {

                if (
                  e.key === "Enter" &&
                  !e.shiftKey &&
                  !e.nativeEvent.isComposing
                ) {

                  e.preventDefault();
                  send();
                }
              }}
            />

            <button
              className="send"
              aria-label="Send message"
              disabled={busy || !query.trim()}
              onClick={() => send()}
            >
              <Send size={20} />
            </button>

          </div>

          <small>
            AI-generated answers may contain errors.
            Never share passwords or OTPs.
          </small>

        </footer>

      </main>


      {modal &&

        <div className="modal-overlay">

          <div
            className="modal"
            role="dialog"
            aria-modal="true"
          >

            <div className="modal-title">

              <h3>{modal.title}</h3>

              <button
                aria-label="Close"
                onClick={() => setModal(null)}
              >
                <X size={20} />
              </button>

            </div>

            {modal.message && <p>{modal.message}</p>}

            {modal.type === "preview" &&

              <>
                <p>{modal.summary}</p>

                <small>
                  Review the summary before saving.
                  Retention: 90 days.
                </small>

                <button
                  className="primary"
                  onClick={saveMemory}
                  disabled={busy}
                >
                  Save memory
                </button>
              </>
            }

            {modal.type === "memories" &&

              <>
                {modal.memories.length === 0 &&
                  <p>No saved memories.</p>
                }

                {modal.memories.map(item => (

                  <div key={item.id} className="memory-card">

                    <p>{item.summary}</p>

                    <small>
                      {new Date(item.updated_at).toLocaleString()}
                    </small>

                  </div>

                ))}

                {modal.memories.length > 0 &&

                  <button
                    className="danger"
                    disabled={busy}
                    onClick={deleteMemories}
                  >
                    Delete saved memories
                  </button>

                }
              </>
            }

            {error && <div className="error">{error}</div>}

          </div>

        </div>
      }

    </div>
  );
}


createRoot(document.getElementById("root")).render(<App />);
