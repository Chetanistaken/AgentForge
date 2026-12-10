# Changelog

All notable changes to AgentForge are documented in this file.

This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- Initial AgentForge project structure and Python package configuration.
- Core task orchestration and task state management.
- Event tracking for task execution.
- Task planning with `Plan`, `PlanStep`, and `TaskDecomposer`.
- Task dependency validation and topological ordering.
- Modular specialist agent architecture.
- Base agent interface with standardized requests and responses.
- Planning, Research, Coding, Automation, and Verification agents.
- Multi-provider LLM integration:
  - Ollama.
  - OpenAI-compatible APIs.
  - Anthropic.
  - Google Gemini.
- Configurable LLM provider integration.
- Capability-based agent routing and agent registry.
- Tool execution framework.
- Calculator tool.
- Filesystem tool.
- HTTP tool.
- Web search provider interface.
- Permission management with deny-by-default behavior.
- Execution policies and approval management.
- Audit logging for tool execution.
- Execution timeouts and retry handling.
- Agent memory system with:
  - In-memory storage.
  - JSON-based persistent storage.
  - Keyword-based memory retrieval.
  - Memory management.
- Short-term conversation memory.
- Long-term memory retrieval across conversations.
- User-based memory ownership and isolation.
- Integration tests covering agent workflows, memory recall, and owner isolation.
- Automated GitHub Actions CI for Python 3.11 and 3.12.
- Ruff linting, Mypy type checking, and Pytest execution.
- MIT License.
- Security policy and contribution guidelines.

### Security

- Added permission controls and approval workflows for tool execution.
- Added ownership checks for memory retrieval.
- Documented security limitations and responsible vulnerability disclosure.

### Documentation

- Added project README.
- Added contribution guidelines.
- Added security policy.
- Added MIT License.

## Release Notes

AgentForge is currently being prepared for its first release, `0.1.0`.

The project is under active development. Security controls are foundational and have not yet undergone a complete production security assessment.

[Unreleased]: https://github.com/Chetanistaken/AgentForge/compare/v0.1.0...HEAD