# AgentLLM Core

Core framework for building AgentLLM agents with plugin support.

## Overview

`agentllm-core` provides the foundational components for creating AI agents that work with the AgentLLM proxy system:

- **BaseAgentWrapper**: Base class for implementing agents
- **BaseToolkitConfig**: Base class for toolkit configuration
- **TokenStorage**: Secure credential management
- **AgentRegistry**: Plugin discovery system via entry points

## Installation

```bash
pip install agentllm-core
```

Or with uv:

```bash
uv pip install agentllm-core
```

## Quick Start

### Creating an Agent

```python
from agentllm.agents.base_agent import BaseAgentWrapper
from agentllm.agents.toolkit_configs.base import BaseToolkitConfig
from agentllm.agents.registry import AgentFactory

class MyAgent(BaseAgentWrapper):
    def _get_agent_name(self) -> str:
        return "my-agent"

    def _get_agent_description(self) -> str:
        return "My custom agent"

    def _initialize_toolkit_configs(self) -> list[BaseToolkitConfig]:
        return []  # Add toolkit configs here

    def _build_agent_instructions(self, user_id: str) -> list[str]:
        return ["You are a helpful assistant."]

class MyAgentFactory(AgentFactory):
    @staticmethod
    def create_agent(shared_db, token_storage, user_id, **kwargs):
        return MyAgent(
            shared_db=shared_db,
            token_storage=token_storage,
            user_id=user_id,
            **kwargs
        )

    @staticmethod
    def get_metadata():
        return {
            "name": "my-agent",
            "description": "My custom agent",
            "mode": "chat",
        }
```

### Registering Your Agent

In your agent package's `pyproject.toml`:

```toml
[project.entry-points."agentllm.agents"]
my-agent = "my_package.agents:MyAgentFactory"
```

### Using the Registry

```python
from agentllm.agents.registry import AgentRegistry

registry = AgentRegistry()
registry.discover_agents()

# Get factory
factory = registry.get_factory("my-agent")

# Create agent instance
agent = factory.create_agent(
    shared_db=db,
    token_storage=storage,
    user_id="user123"
)

# Run agent
response = await agent.arun("Hello, agent!")
```

## Architecture

### Base Classes

**BaseAgentWrapper**
- Template method pattern for agent implementation
- Handles Agno agent lifecycle and streaming
- Manages toolkit configuration and user isolation
- Converts Agno events to LiteLLM format

**BaseToolkitConfig**
- Abstract base for toolkit configuration
- Credential extraction and validation
- Per-user configuration storage
- Required vs. optional toolkit support

**TokenStorage**
- SQLite-backed credential storage
- OAuth token management
- API key storage
- Per-user isolation

### Plugin System

**AgentRegistry**
- Discovers agents via Python entry points
- Validates factory implementations
- Collects agent metadata
- Thread-safe agent management

**AgentFactory**
- Abstract base for agent factories
- Standardized agent creation interface
- Metadata provision for proxy config

## Development

### Running Tests

```bash
# Install dev dependencies
uv pip install -e ".[dev]"

# Run tests
pytest

# Run with coverage
pytest --cov=agentllm --cov-report=html
```

### Type Checking

```bash
mypy src/agentllm
```

### Linting

```bash
ruff check src/
ruff format src/
```

## API Reference

See [docs/api.md](docs/api.md) for complete API documentation.

## Examples

See [examples/](examples/) directory for:
- Minimal agent implementation
- Toolkit configuration examples
- Plugin registration examples

## Contributing

Contributions welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Related Projects

- [agentllm-agents-rhdh](https://github.com/yourorg/agentllm-agents-rhdh) - RHDH-specific agents
- [agentllm-agents-demo](https://github.com/yourorg/agentllm-agents-demo) - Demo agents
- [agentllm-deploy](https://github.com/yourorg/agentllm-deploy) - Deployment configurations
