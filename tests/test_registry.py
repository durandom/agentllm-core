"""Tests for AgentRegistry."""

import pytest
from agentllm.agents.registry import AgentRegistry, AgentFactory


class MockAgentFactory(AgentFactory):
    """Mock factory for testing."""

    @staticmethod
    def create_agent(shared_db, token_storage, user_id, **kwargs):
        return None

    @staticmethod
    def get_metadata():
        return {
            "name": "mock-agent",
            "description": "Mock agent for testing",
            "mode": "chat",
        }


def test_registry_initialization():
    """Test that registry initializes correctly."""
    registry = AgentRegistry()
    assert registry is not None
    assert len(registry.list_agents()) == 0


def test_registry_discover():
    """Test agent discovery."""
    registry = AgentRegistry()
    registry.discover_agents()
    # Should not crash even if no agents registered
    assert isinstance(registry.list_agents(), list)


def test_factory_validation():
    """Test that factory is valid AgentFactory subclass."""
    assert issubclass(MockAgentFactory, AgentFactory)
    metadata = MockAgentFactory.get_metadata()
    assert metadata["name"] == "mock-agent"
