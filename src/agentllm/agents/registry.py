"""
Agent Registry - Plugin Discovery System

This module provides the AgentRegistry class which discovers and manages
agents registered via Python entry points.
"""

from abc import ABC, abstractmethod
from importlib.metadata import entry_points
from typing import Any, Dict, Optional, Type
from loguru import logger


class AgentFactory(ABC):
    """
    Abstract base class for agent factories.

    Each agent package must implement a factory that creates agent instances.
    The factory is registered via entry points in pyproject.toml.
    """

    @staticmethod
    @abstractmethod
    def create_agent(
        shared_db: Any,
        token_storage: Any,
        user_id: str,
        session_id: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs: Any,
    ) -> Any:
        """
        Create an agent instance.

        Args:
            shared_db: Shared database instance (SqliteDb)
            token_storage: Token storage instance (TokenStorage)
            user_id: User ID for this agent instance
            session_id: Optional session ID for conversation history
            temperature: Optional temperature parameter for the model
            max_tokens: Optional max tokens parameter for the model
            **kwargs: Additional keyword arguments for the agent

        Returns:
            Agent instance (subclass of BaseAgentWrapper)
        """
        pass

    @staticmethod
    def get_metadata() -> Dict[str, Any]:
        """
        Get agent metadata for proxy configuration.

        Returns:
            Dictionary with agent metadata:
                - name: Agent name (e.g., "release-manager")
                - description: Agent description
                - mode: Agent mode (e.g., "chat")
                - requires_env: List of required environment variables
        """
        return {
            "name": "unknown",
            "description": "No description provided",
            "mode": "chat",
            "requires_env": [],
        }


class AgentRegistry:
    """
    Registry for discovering and managing agent plugins.

    Agents are discovered via Python entry points in the "agentllm.agents" group.
    Each entry point should reference an AgentFactory subclass.

    Example entry point registration in pyproject.toml:

        [project.entry-points."agentllm.agents"]
        my-agent = "my_package.agents:MyAgentFactory"
    """

    ENTRY_POINT_GROUP = "agentllm.agents"

    def __init__(self):
        """Initialize the agent registry."""
        self._factories: Dict[str, Type[AgentFactory]] = {}
        self._metadata: Dict[str, Dict[str, Any]] = {}

    def discover_agents(self) -> None:
        """
        Discover agents via entry points.

        This method scans all installed packages for entry points in the
        "agentllm.agents" group and loads the corresponding factories.
        """
        logger.info(f"Discovering agents via entry points (group: {self.ENTRY_POINT_GROUP})")

        discovered_eps = entry_points()

        # Handle different versions of importlib.metadata
        if hasattr(discovered_eps, 'select'):
            # Python 3.10+
            agent_eps = discovered_eps.select(group=self.ENTRY_POINT_GROUP)
        else:
            # Python 3.9
            agent_eps = discovered_eps.get(self.ENTRY_POINT_GROUP, [])

        for ep in agent_eps:
            try:
                logger.debug(f"Loading entry point: {ep.name} = {ep.value}")
                factory_class = ep.load()

                # Validate factory
                if not issubclass(factory_class, AgentFactory):
                    logger.error(
                        f"Entry point {ep.name} does not reference an AgentFactory subclass"
                    )
                    continue

                # Register factory
                self._factories[ep.name] = factory_class

                # Get metadata
                try:
                    metadata = factory_class.get_metadata()
                    self._metadata[ep.name] = metadata
                except Exception as e:
                    logger.warning(
                        f"Failed to get metadata for agent {ep.name}: {e}"
                    )
                    self._metadata[ep.name] = {
                        "name": ep.name,
                        "description": "No description available",
                        "mode": "chat",
                    }

                logger.info(f"✓ Registered agent: {ep.name}")

            except Exception as e:
                logger.error(f"Failed to load entry point {ep.name}: {e}")

        logger.info(f"Discovered {len(self._factories)} agent(s)")

    def get_factory(self, agent_name: str) -> Optional[Type[AgentFactory]]:
        """
        Get agent factory by name.

        Args:
            agent_name: Name of the agent (e.g., "release-manager")

        Returns:
            AgentFactory class, or None if not found
        """
        return self._factories.get(agent_name)

    def get_all_factories(self) -> Dict[str, Type[AgentFactory]]:
        """
        Get all registered agent factories.

        Returns:
            Dictionary mapping agent names to factory classes
        """
        return self._factories.copy()

    def get_metadata(self, agent_name: str) -> Optional[Dict[str, Any]]:
        """
        Get metadata for a specific agent.

        Args:
            agent_name: Name of the agent

        Returns:
            Metadata dictionary, or None if agent not found
        """
        return self._metadata.get(agent_name)

    def get_all_metadata(self) -> Dict[str, Dict[str, Any]]:
        """
        Get metadata for all registered agents.

        Returns:
            Dictionary mapping agent names to metadata dictionaries
        """
        return self._metadata.copy()

    def list_agents(self) -> list[str]:
        """
        List all registered agent names.

        Returns:
            List of agent names
        """
        return list(self._factories.keys())

    def is_registered(self, agent_name: str) -> bool:
        """
        Check if an agent is registered.

        Args:
            agent_name: Name of the agent

        Returns:
            True if agent is registered, False otherwise
        """
        return agent_name in self._factories
