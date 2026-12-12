import { useState, useEffect } from "react";
import {
  Bot,
  Search,
  Send,
  Sparkles,
  Terminal,
  CheckCircle2,
  AlertCircle,
  Loader2,
  Cpu,
  Activity,
} from "lucide-react";
import "./App.css";

function App() {
  const [description, setDescription] = useState("");
  const [selectedAgent, setSelectedAgent] = useState("research");
  const [agents, setAgents] = useState([]);
  const [result, setResult] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch("/api/agents")
      .then((res) => res.json())
      .then((data) => setAgents(data.agents || []))
      .catch(() => setError("Could not connect to AgentForge backend."));
  }, []);

  async function runTask(e) {
    e.preventDefault();

    if (!description.trim()) return;

    setLoading(true);
    setResult("");
    setError("");

    try {
      const response = await fetch("/api/tasks", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
  description,
  agent: selectedAgent,
}),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Task execution failed.");
      }

      setResult(data.result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon"><Bot size={25} /></div>
          <div>
            <h2>AgentForge</h2>
            <span>STUDIO</span>
          </div>
        </div>

        <div className="sidebar-label">WORKSPACE</div>
        <div className="nav-item active">
          <Activity size={18} /> Dashboard
        </div>
        <div className="nav-item">
          <Bot size={18} /> Agents
        </div>
        <div className="nav-item">
          <Terminal size={18} /> Task History
        </div>

        <div className="sidebar-bottom">
          <div className="status-dot" />
          Backend connected
          <span className="version">v0.1.0</span>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <span className="breadcrumb">Workspace /</span> Dashboard
          </div>
          <div className="system-status">
            <span className="status-dot" /> System online
          </div>
        </header>

        <section className="content">
          <div className="welcome">
            <div className="eyebrow"><Sparkles size={15} /> AI AGENT WORKSPACE</div>
            <h1>Build. Execute. <span>Automate.</span></h1>
            <p>
              Give your AI agent a task. AgentForge will process it and return
              the result.
            </p>
          </div>

          <div className="stats">
            <div className="stat-card">
              <div className="stat-icon"><Bot /></div>
              <div>
                <span>Registered agents</span>
                <h2>{agents.length || "—"}</h2>
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-icon"><Cpu /></div>
              <div>
                <span>Active agent</span>
                <h2>Research</h2>
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-icon"><Activity /></div>
              <div>
                <span>Execution status</span>
                <h2>{loading ? "Running" : "Idle"}</h2>
              </div>
            </div>
          </div>

          <div className="workspace-grid">
            <section className="panel task-panel">
              <div className="panel-heading">
                <div>
                  <h3>New task</h3>
                  <p>Send an instruction to your AI agent.</p>
                </div>
                <span className="tag">{selectedAgent.toUpperCase()} AGENT</span>
              </div>

              <form onSubmit={runTask}>
                <label>Select AI Agent</label>
<select
  value={selectedAgent}
  onChange={(e) => setSelectedAgent(e.target.value)}
  className="agent-select"
>
  {agents.map((agent) => (
    <option key={agent.name} value={agent.name}>
      {agent.name.toUpperCase()} — {agent.description}
    </option>
  ))}
</select>
                <label>Task instructions</label>
                <textarea
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Example: Design a Python-based expense tracker with SQLite, authentication, and a clean project architecture..."
                  rows={7}
                />

                <div className="input-footer">
                  <span>Be specific for better results.</span>
                  <button type="submit" disabled={loading || !description.trim()}>
                    {loading ? (
                      <><Loader2 className="spin" size={17} /> Running...</>
                    ) : (
                      <><Send size={16} /> Execute task</>
                    )}
                  </button>
                </div>
              </form>

              {error && (
                <div className="error-box">
                  <AlertCircle size={18} /> {error}
                </div>
              )}
            </section>

            <section className="panel agents-panel">
              <div className="panel-heading">
                <div>
                  <h3>Agent registry</h3>
                  <p>Available framework agents.</p>
                </div>
                <Search size={18} className="muted-icon" />
              </div>

              <div className="agent-list">
                {agents.map((agent) => (
                  <div className="agent-row" key={agent.name}>
                    <div className="agent-avatar"><Bot size={19} /></div>
                    <div className="agent-info">
                      <strong>{agent.name}</strong>
                      <span>{agent.status}</span>
                    </div>
                    <span className={`agent-status ${agent.status === "available" ? "available" : ""}`}>
                      {agent.status === "available" ? "● Ready" : "Coming soon"}
                    </span>
                  </div>
                ))}
              </div>
            </section>
          </div>

          <section className="panel output-panel">
            <div className="panel-heading">
              <div>
                <h3>Execution output</h3>
                <p>Agent responses will appear here.</p>
              </div>
              <span className="tag">OUTPUT</span>
            </div>

            <div className="output-content">
              {loading ? (
                <div className="empty-state">
                  <Loader2 className="spin" size={28} />
                  <strong>Agent is thinking...</strong>
                  <span>Waiting for the Research Agent response.</span>
                </div>
              ) : result ? (
                <div className="result">
                  <div className="result-title">
                    <CheckCircle2 size={18} /> Task completed
                  </div>
                  <pre>{result}</pre>
                </div>
              ) : (
                <div className="empty-state">
                  <Terminal size={28} />
                  <strong>No execution yet</strong>
                  <span>Submit a task to see your first result.</span>
                </div>
              )}
            </div>
          </section>

          <footer>AGENTFORGE STUDIO · BUILT ON THE AGENTFORGE FRAMEWORK</footer>
        </section>
      </main>
    </div>
  );
}

export default App;