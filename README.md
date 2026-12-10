
# AgentForge

**A modular, provider-independent framework for building and orchestrating autonomous AI agents.**

AgentForge is a Python-based project designed to coordinate specialist AI agents, integrate multiple LLM providers, execute tools securely, and manage persistent memory.

## Project Status

**Active development**

The core orchestration, agent architecture, LLM integration, routing, tool execution, security, and memory foundations have been implemented.

## Architecture

```text
User Input
    |
    v
Orchestrator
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
    v
LLM Provider
    |
    v
Tool Registry
    |
    v
Security & Permissions
    |
    v
Execution Engine
    |
    v
Verification
    |
    v
Memory System
```

## Core Features

### 1. Core Orchestration
- Task lifecycle management.
- Task planning and decomposition.
- Dependency validation.
- Execution ordering.
- Event tracking.

### 2. Modular Agent Architecture
Specialist agents include:
- Planning Agent
- Research Agent
- Coding Agent
- Automation Agent
- Verification Agent

### 3. Multi-Provider LLM Integration
Provider architecture supporting:
- Ollama
- OpenAI-compatible APIs
- Anthropic
- Google Gemini

### 4. Capability-Based Routing
- Agent registration and discovery.
- Capability matching.
- Explicit agent selection.
- Automatic keyword-based routing.
- Ambiguity and unsupported capability handling.

### 5. Tool System
- Tool registration and discovery.
- Calculator tool with restricted expression evaluation.
- Workspace-confined filesystem operations.
- HTTP request tool.
- Web search provider interface.

### 6. Security & Governance
- Permission management.
- Allow and deny policies.
- Approval workflows.
- Execution audit logging.
- Deny-by-default permissions.

### 7. Execution Engine
- Centralized tool execution.
- Permission and policy enforcement.
- Approval handling.
- Timeout management.
- Configurable retry policies.
- Execution auditing.

### 8. Agent Memory System
- Short-term conversation memory.
- Long-term memory.
- In-memory storage.
- JSON-based persistent storage.
- Keyword-based memory retrieval.
- Memory creation, retrieval, updating, and deletion.
- Conversation-specific context retrieval.

**Note:** Memory is currently a standalone subsystem. Automatic memory injection into agent prompts and embedding-based semantic retrieval are future improvements.

## Project Structure

```text
AgentForge/
├── agentforge/
│   ├── agents/
│   ├── core/
│   ├── execution/
│   ├── llm/
│   ├── memory/
│   ├── routing/
│   ├── security/
│   └── tools/
├── tests/
│   └── unit/
├── docs/
│   └── architecture/
├── pyproject.toml
└── README.md
```

## Technology Stack

- Python 3.11+
- pytest
- pytest-asyncio
- Ruff
- Mypy
- HTTPX
- JSON-based persistence

## Development Setup

Clone the repository:

```bash
git clone https://github.com/Chetanistaken/AgentForge.git
cd AgentForge
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install the project and development dependencies according to `pyproject.toml`.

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

## Development Philosophy

AgentForge is being developed around these principles:

- Modular and extensible architecture.
- Provider independence.
- Separation of responsibilities.
- Explicit permissions and user approval.
- Testable components.
- Secure tool execution.
- Pluggable storage and retrieval.

## Roadmap

Potential future improvements:

- Integrate memory directly into agent execution.
- Embedding-based semantic memory retrieval.
- Persistent vector storage.
- More LLM providers.
- Streaming responses.
- More tools and integrations.
- Advanced planning and multi-agent collaboration.
- End-to-end agent execution workflows.

## License

License information will be added when the project license is finalized.
```
