# memory/session_memory.py
from typing import Any, Dict, Optional

class SessionMemory:
    """Simple session memory to store agent state."""

    def __init__(self):
        self.memory = {}

    def save(self, key: str, value: Any) -> str:
        """
        Saves a value to the session memory.
        Returns a confirmation message for the Agent.
        """
        self.memory[key] = value
        return f"Saved '{key}' to session memory."

    def load(self, key: str) -> Any:
        """
        Retrieves a value from the session memory.
        Returns the value or a default message if not found.
        """
        return self.memory.get(key, "Not found in session memory")

    def clear(self) -> str:
        """
        Clears the session memory.
        """
        self.memory = {}
        return "Session memory cleared."
