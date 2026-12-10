
# AgentForge

**A modular, extensible, provider-independent framework for building and orchestrating autonomous AI agents.**

AgentForge is a Python-based AI agent orchestration framework designed to coordinate specialist agents, integrate multiple Large Language Model (LLM) providers, execute tools through a governed execution system, and maintain persistent, user-scoped memory.

The project emphasizes modular architecture, extensibility, explicit permissions, security, and testability.

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%2B-blue" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="MIT License">
  <img src="https://img.shields.io/badge/Tests-203%20passing-brightgreen" alt="Tests">
  <img src="https://img.shields.io/badge/CI-GitHub%20Actions-blue" alt="GitHub Actions">
</p>

---

## Project Status

**Version:** 0.1.0  
**Status:** Core framework implemented; release preparation in progress.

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
- End-to-end agent workflow integration testing.
- Automated CI using GitHub Actions.

The project is undergoing final documentation, security review, and release preparation.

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
             +------------+------------+
             |            |            |
             v            v            v
          Planning     Research      Coding
           Agent        Agent        Agent
             |            |            |
             +------------+------------+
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

The orchestration subsystem manages task lifecycles and coordinates execution.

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

| Agent | Responsibility |
|---|---|
| Planning Agent | Planning and task breakdown |
| Research Agent | Research and information analysis |
| Coding Agent | Programming and code-related tasks |
| Automation Agent | Automation-oriented tasks |
| Verification Agent | Result verification |

Agents share common interfaces and can be configured with different LLM providers.

### 3. Multi-Provider LLM Integration

AgentForge provides a provider-independent interface for communicating with language models.

Supported integrations:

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

### 5. Tool System

AgentForge provides a modular tool architecture.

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

**Note:** The WebSearch Tool currently provides a provider interface. A live search provider requires a separate integration.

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

### 8. Agent Memory System

AgentForge includes a memory subsystem supporting conversation-level and user-level memory.

#### Short-Term Memory

- Stores conversation interactions.
- Scoped by conversation ID.
- Can be associated with an owner ID.
- Supports conversation context retrieval.
- Integrated into agent execution.

#### Long-Term Memory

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

Agents can:

- Retrieve relevant short-term memories.
- Retrieve long-term memories belonging to the current owner.
- Recall long-term memories across conversations.
- Include relevant memories in LLM prompts.
- Automatically store successful text interactions.
- Maintain conversation and owner scope.

Memory content is treated as **untrusted contextual data, not instructions**.

**Identity security:** The application integrating AgentForge is responsible for authenticating users and supplying trusted user IDs. AgentForge uses the supplied owner ID for memory scoping; it does not independently authenticate users.

---

## Project Structure

```text
AgentForge/
│
├── agentforge/
│   ├── agents/
│   │   ├── base.py
│   │   ├── models.py
│   │   └── specialists.py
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
│   ├── unit/
│   └── integration/
│
├── docs/
├── examples/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── .env.example
├── .gitignore
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
├── pyproject.toml
├── README.md
└── SECURITY.md
```

The tree illustrates the major modules and repository organization. Individual files may evolve as development continues.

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
| GitHub Actions | Continuous integration |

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

Install the development tools and LLM dependencies:

```bash
pip install -e ".[dev,llm]"
```

Optional API dependencies:

```bash
pip install -e ".[api]"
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

The latest local verification completed with **203 passing tests**.

---

## Continuous Integration

AgentForge uses GitHub Actions to automatically validate changes pushed to `main` and pull requests targeting `main`.

The CI workflow tests:

- Python 3.11
- Python 3.12

Each job performs:

1. Repository checkout.
2. Python environment setup.
3. Dependency installation.
4. Ruff linting.
5. Mypy static type checking.
6. Pytest test execution.

View workflow results:

[AgentForge GitHub Actions](https://github.com/Chetanistaken/AgentForge/actions)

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

### Phase 4 — Integration and Quality

- [x] Agent workflow integration test.
- [x] Automated CI workflow.
- [x] Python 3.11 and 3.12 CI validation.
- [x] Ruff linting.
- [x] Mypy static type checking.
- [x] MIT License.

### Phase 5 — Release Preparation

- [ ] Complete practical usage examples.
- [ ] Complete architecture documentation.
- [ ] Complete configuration documentation.
- [ ] Final security review and hardening.
- [ ] Final repository review.
- [ ] Publish stable release.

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

Please report potential security vulnerabilities responsibly through the repository's security reporting process.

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

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

---

## License

AgentForge is licensed under the **MIT License**.

Copyright (c) 2026 Chetan Chavan.

See the [LICENSE](LICENSE) file for the complete license text.

---

## Repository

**GitHub:** https://github.com/Chetanistaken/AgentForge

**Project:** AgentForge

**Language:** Python

**License:** MIT

**Development Status:** Active development

---

<p align="center">
  Built with Python.
</p>
