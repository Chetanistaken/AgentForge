# Contributing to AgentForge

Thank you for your interest in contributing to AgentForge!

Contributions, bug reports, feature suggestions, documentation improvements, and code reviews are welcome.

## 1. Getting Started

### Prerequisites

- Python 3.11 or newer.
- Git.
- GitHub account.
- Basic knowledge of Python and asynchronous programming.

### Fork and Clone

Fork the repository:

https://github.com/Chetanistaken/AgentForge

Clone your fork:

```bash
git clone https://github.com/YOUR_USERNAME/AgentForge.git
cd AgentForge
```

Add the original repository as an upstream remote:

```bash
git remote add upstream https://github.com/Chetanistaken/AgentForge.git
```

## 2. Development Environment

Create a virtual environment:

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

Install development and LLM dependencies:

```bash
pip install -e ".[dev,llm]"
```

## 3. Create a Feature Branch

For a new feature:

```bash
git checkout -b feature/your-feature-name
```

For a bug fix:

```bash
git checkout -b fix/issue-description
```

Keep changes focused on a single logical task.

## 4. Development Guidelines

Please follow these principles:

- Keep components modular and maintain clear responsibilities.
- Follow existing architecture and naming conventions.
- Use type hints for functions and methods.
- Write clear docstrings where appropriate.
- Prefer asynchronous implementations when consistent with existing interfaces.
- Avoid unnecessary dependencies.
- Handle errors explicitly.
- Respect security and permission boundaries.
- Never expose API keys, credentials, or sensitive information.
- Add tests for new functionality and bug fixes.

### Architecture

AgentForge is organized around independent subsystems:

- Core orchestration.
- Specialist agents.
- LLM providers.
- Agent routing.
- Tool execution.
- Security and governance.
- Memory management.

New functionality should integrate with the appropriate subsystem without unnecessarily coupling unrelated components.

## 5. Testing Requirements

Before submitting a contribution, run the following checks.

### Ruff

```bash
ruff check agentforge tests
```

### Mypy

```bash
mypy agentforge
```

### Pytest

```bash
python -m pytest -q
```

All checks should pass before submitting a pull request.

New functionality should include relevant unit or integration tests.

## 6. Commit Guidelines

Use clear and descriptive commit messages.

Examples:

```text
Add new memory retrieval strategy
Fix agent routing validation
Improve HTTP tool security
Add integration tests for memory isolation
Update architecture documentation
```

Keep commits focused on a single logical change.

## 7. Submit a Pull Request

Push your feature branch:

```bash
git push origin feature/your-feature-name
```

Open a pull request against the `main` branch of the original repository.

Include:

- A clear title.
- Description and purpose of the changes.
- Related issue, if applicable.
- Tests performed.
- Relevant screenshots or examples, if applicable.

GitHub Actions will automatically run the project's quality checks and tests.

## 8. Reporting Bugs

When reporting a bug, include:

- A clear description.
- Steps to reproduce.
- Expected behavior.
- Actual behavior.
- Relevant error messages.
- Python version and environment details.

Do not include credentials or sensitive information.

## 9. Suggesting Features

Feature suggestions are welcome.

Please explain:

- The problem being addressed.
- The proposed functionality.
- How it fits into AgentForge's architecture.
- Potential implementation considerations.

## 10. Security Issues

Do not report security vulnerabilities through public GitHub issues.

Follow the responsible disclosure process described in [SECURITY.md](SECURITY.md).

## 11. Code of Conduct

Contributors are expected to communicate respectfully and professionally.

Be constructive, considerate, and welcoming when interacting with other contributors.

## 12. License

By contributing to AgentForge, you agree that your contributions will be licensed under the project's MIT License.

See [LICENSE](LICENSE) for details.

---

Thank you for helping improve AgentForge!

**Repository:** https://github.com/Chetanistaken/AgentForge
