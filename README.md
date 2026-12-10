
# AgentForge

**A modular, extensible, provider-independent framework for building and orchestrating autonomous AI agents.**

AgentForge is a Python-based agent framework designed to coordinate specialist agents, integrate multiple Large Language Model (LLM) providers, execute tools through a governed execution system, and maintain persistent, user-scoped memory.

The project focuses on modular architecture, extensibility, explicit permissions, security, and testability.

---

## Project Status

**Core framework implementation — finalization in progress.**

Implemented subsystems:

- Core orchestration and task management.
- Modular specialist agent architecture.
- Multi-provider LLM integration.
- Capability-based agent routing.
- Tool registration and execution.
- Security and permission governance.
- Timeout and retry management.
- Short-term and long-term memory.
- Agent-memory integration.
- Owner-scoped memory retrieval and persistence.

The next development phase focuses on end-to-end integration, practical examples, documentation, security hardening, and release preparation.

---

## Architecture

```text
                    User Request
                         |
                         v
                  Core Orchestrator
                         |
                         v
                      Planner
                         |
                         v
                  Task Decomposer
                         |
                         v
                    Agent Router
                         |
                         v
                 Specialist Agents
                         |
             +-----------+-----------+
             |           |           |
             v           v           v
          Planning    Research     Coding
           Agent       Agent       Agent
             |           |           |
             +-----------+-----------+
                         |
                         v
                    LLM Provider
                         |
                         v
                    Tool Registry
                         |
                         v
                 Security Governance
                         |
                         v
                  Execution Engine
                         |
                         v
                    Verification
                         |
                         v
                    Memory System
                         |
             +-----------+-----------+
             |                       |
             v                       v
       Short-Term Memory       Long-Term Memory
       Conversation Scope      User Owner Scope
```

The architecture separates orchestration, reasoning, routing, tool execution, security, and memory into independent modules.

---

## Core Features

### 1. Core Orchestration

The orchestration subsystem manages the lifecycle of tasks and coordinates execution.

Features:

- Task lifecycle management.
- Task state tracking.
- Task planning.
- Task decomposition.
- Dependency validation.
- Topological execution ordering.
- Event tracking.
- Execution state management.

### 2. Modular Agent Architecture

AgentForge uses a specialist-agent architecture.

Implemented agents:

| Agent | Responsibility |
|---|---|
| Planning Agent | Planning and task breakdown |
| Research Agent | Research and information analysis |
| Coding Agent | Programming and code-related tasks |
| Automation Agent | Automation-oriented tasks |
| Verification Agent | Result verification |

The architecture supports shared agent interfaces and configurable LLM providers.

### 3. Multi-Provider LLM Integration

AgentForge provides a provider-independent interface for communicating with language models.

Supported provider integrations:

- Ollama
- OpenAI-compatible APIs
- Anthropic
- Google Gemini

Features:

- Common LLM provider interface.
- Provider configuration.
- Model configuration.
- Standardized chat messages.
- Generation requests and responses.
- Token usage metadata.
- Provider-specific adapters.
- Centralized provider factory.

Additional providers can be integrated through the provider interface.

### 4. Capability-Based Agent Routing

The routing subsystem identifies suitable agents based on their registered capabilities.

Features:

- Agent registration.
- Agent discovery.
- Capability matching.
- Explicit agent selection.
- Keyword-based automatic routing.
- Routing decisions.
- Ambiguity handling.
- Unsupported capability handling.

The routing architecture is designed to be extensible as additional agents are introduced.

### 5. Tool System

AgentForge provides a modular tool architecture.

Implemented tools:

| Tool | Function |
|---|---|
| Calculator Tool | Restricted mathematical expression evaluation |
| FileSystem Tool | Workspace-confined filesystem operations |
| HTTP Tool | HTTP GET and POST requests |
| WebSearch Tool | Web search provider interface |

Features:

- Tool registration and discovery.
- Standardized tool interfaces.
- Tool input validation.
- Tool execution results.
- Pluggable tool implementations.

The WebSearch Tool currently provides a provider interface; a live search provider is a separate integration.

### 6. Security and Governance

Security is implemented as a separate subsystem governing tool execution.

Features:

- Permission management.
- Deny-by-default permissions.
- Allow and deny policies.
- Explicit approval workflows.
- Execution audit logging.
- In-memory audit logger.
- Centralized execution authorization.

Security policies are evaluated before protected tool operations are executed.

### 7. Execution Engine

The execution subsystem coordinates tool execution and applies security controls.

Features:

- Centralized tool execution.
- Permission enforcement.
- Policy evaluation.
- Approval handling.
- Execution timeouts.
- Configurable retry policies.
- Execution auditing.
- Execution result handling.

The execution engine is designed to separate tool implementation from execution governance.

### 8. Agent Memory System

AgentForge includes a memory subsystem supporting conversation-level and user-level memory.

#### Memory Types

**Short-Term Memory**

- Stores conversation interactions.
- Scoped by conversation ID.
- Can be associated with an owner ID.
- Supports conversation context retrieval.
- Integrated into agent execution.

**Long-Term Memory**

- Stores persistent user-related information.
- Scoped by owner ID.
- Can be recalled across different conversations.
- Isolated between different owners.

#### Memory Storage

Implemented storage backends:

- In-memory storage.
- JSON-based persistent storage.

#### Memory Management

Features:

- Memory creation.
- Memory retrieval.
- Memory updating.
- Memory deletion.
- Memory clearing.
- Memory listing.
- Owner-based filtering.
- Conversation-based filtering.
- JSON serialization and deserialization.
- Persistent storage with atomic file replacement.

#### Memory Retrieval

The current retrieval implementation uses keyword-based matching.

Features:

- Query-based memory retrieval.
- Token overlap scoring.
- Relevance-based ranking.
- Configurable retrieval limits.

#### Agent Integration

Memory is integrated into the agent execution lifecycle.

Agents can:

- Retrieve relevant short-term memories.
- Retrieve long-term memories belonging to the current owner.
- Recall long-term memories across conversations.
- Include relevant memories in LLM prompts.
- Automatically store successful text interactions.
- Maintain conversation and owner scope.

Memory content is explicitly treated as **untrusted contextual data, not instructions**.

**Identity security:** The application integrating AgentForge is responsible for authenticating users and supplying trusted user IDs. AgentForge uses the provided owner ID for memory scoping; it does not independently authenticate users.

---

## Project Structure

```text
AgentForge/
│
├── agentforge/
│   │
│   ├── agents/
│   │   ├── base.py
│   │   ├── models.py
│   │   └── specialists/
│   │
│   ├── core/
│   │   ├── exceptions.py
│   │   ├── events.py
│   │   ├── state.py
│   │   ├── planner.py
│   │   ├── decomposer.py
│   │   └── orchestrator.py
│   │
│   ├── execution/
│   │   ├── engine.py
│   │   ├── runner.py
│   │   ├── retry.py
│   │   └── timeout.py
│   │
│   ├── llm/
│   │   ├── base.py
│   │   ├── models.py
│   │   ├── factory.py
│   │   └── providers/
│   │
│   ├── memory/
│   │   ├── models.py
│   │   ├── manager.py
│   │   ├── store.py
│   │   ├── json_store.py
│   │   └── retrieval.py
│   │
│   ├── routing/
│   │   ├── agent_router.py
│   │   ├── registry.py
│   │   └── strategies.py
│   │
│   ├── security/
│   │   ├── permissions.py
│   │   ├── policies.py
│   │   ├── approvals.py
│   │   └── audit.py
│   │
│   └── tools/
│       ├── base.py
│       ├── registry.py
│       └── implementations/
│
├── tests/
│   └── unit/
│
├── docs/
│   └── architecture/
│
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

*The tree illustrates the major modules; individual filenames may evolve as development continues.*

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11+ | Primary programming language |
| HTTPX | Asynchronous HTTP communication |
| pytest | Testing framework |
| pytest-asyncio | Asynchronous testing |
| Ruff | Linting and code quality |
| Mypy | Static type checking |
| JSON | Persistent memory storage |
| Git and GitHub | Version control and collaboration |

---

## Installation and Setup

### Prerequisites

- Python 3.11 or newer.
- Git.
- A compatible LLM provider.
- API credentials for providers that require authentication.

### 1. Clone the repository

```bash
git clone https://github.com/Chetanistaken/AgentForge.git
cd AgentForge
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it.

**macOS / Linux:**

```bash
source .venv/bin/activate
```

**Windows:**

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -e ".[dev]"
```

### 4. Configure environment variables

Copy the example environment file:

```bash
cp .env.example .env
```

Configure the required provider credentials and settings in `.env` according to the provider you intend to use.

Never commit real API keys or secrets to GitHub.

---

## Running Tests

Run the complete test suite:

```bash
python -m pytest -v
```

Run linting:

```bash
ruff check agentforge tests
```

Run static type checking:

```bash
mypy agentforge
```

Run all quality checks:

```bash
ruff check agentforge tests && mypy agentforge && python -m pytest -q
```

---

## Development Principles

AgentForge follows these architectural principles:

1. **Modularity** — Independent components with clear responsibilities.
2. **Provider Independence** — Common interfaces for different LLM providers.
3. **Extensibility** — New agents, tools, providers, and storage backends can be added.
4. **Separation of Responsibilities** — Orchestration, routing, execution, security, and memory remain distinct subsystems.
5. **Security First** — Explicit permissions, approval workflows, and execution auditing.
6. **Testability** — Components are designed to support isolated testing.
7. **Controlled Execution** — Tool execution is governed by centralized policies.
8. **Memory Isolation** — Conversation and owner scopes control memory retrieval.

---

## Roadmap

### Phase 1 — Core Framework

- [x] Project foundation.
- [x] Core orchestration.
- [x] Modular agent architecture.
- [x] Multi-provider LLM integration.
- [x] Agent–LLM integration.
- [x] Capability-based routing.

### Phase 2 — Tools and Execution

- [x] Tool registration and execution.
- [x] Security and permission governance.
- [x] Approval workflows.
- [x] Execution engine.
- [x] Timeout and retry handling.
- [x] Execution auditing.

### Phase 3 — Memory

- [x] Agent memory models.
- [x] In-memory storage.
- [x] JSON persistence.
- [x] Keyword-based retrieval.
- [x] Agent-memory integration.
- [x] Automatic short-term memory storage.
- [x] Owner-scoped memory.
- [x] Long-term memory retrieval across conversations.
- [x] User memory isolation.

### Phase 4 — Finalization

- [ ] End-to-end integration tests.
- [ ] Complete practical usage examples.
- [ ] Architecture documentation.
- [ ] Configuration documentation.
- [ ] Security review and hardening.
- [ ] Continuous integration workflow.
- [ ] Finalize license.
- [ ] Prepare stable release.

### Future Enhancements

- Embedding-based semantic memory retrieval.
- Vector database integration.
- LLM response streaming.
- Additional LLM providers.
- More built-in tools.
- Advanced multi-agent collaboration.
- Improved planning strategies.
- Production-grade observability.
- Distributed execution.
- Advanced memory lifecycle management.

---

## Security Considerations

AgentForge includes foundational security controls, but it should not yet be considered production-hardened.

Important considerations:

- Applications must authenticate users before supplying owner IDs.
- Tool permissions should follow the principle of least privilege.
- Sensitive credentials must be stored outside source control.
- Filesystem and HTTP operations require deployment-specific security review.
- Network access restrictions should be strengthened for production environments.
- Memory content should always be treated as untrusted input.
- Approval and audit mechanisms should be configured according to application requirements.

---

## Contributing

Contributions and suggestions are welcome.

A typical contribution workflow:

1. Fork the repository.
2. Create a feature branch.
3. Implement the change.
4. Add or update tests.
5. Run Ruff, Mypy, and pytest.
6. Submit a pull request.

Keep contributions modular and consistent with the existing architecture.

---

## License

License information will be added when the project license is finalized.

---

## Repository

**GitHub:** [Chetanistaken/AgentForge](https://github.com/Chetanistaken/AgentForge)

**Project:** AgentForge

**Language:** Python

**Development Status:** Active development
