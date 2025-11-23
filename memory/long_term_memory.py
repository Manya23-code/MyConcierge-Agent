import json
import os
from typing import Any, Dict, Optional

class LongTermMemory:
    """A simple persistent memory using JSON storage."""

    def __init__(self, filename: str = "long_term_memory.json"):
        self.filename = filename

        # If file does not exist, create an empty memory file
        if not os.path.exists(self.filename):
            with open(self.filename, "w") as f:
                json.dump({}, f)

    def save(self, key: str, value: Any) -> str:
        """
        Saves a key-value pair to the persistent JSON file.
        Returns a success message for the Agent.
        """
        data = self._load_all()
        data[key] = value
        
        with open(self.filename, "w") as f:
            json.dump(data, f, indent=4)
            
        return f"Successfully saved information to long-term memory under key: '{key}'"

    def load(self, key: str) -> Any:
        """
        Retrieves a value from memory by key. 
        Returns None if the key does not exist.
        """
        data = self._load_all()
        return data.get(key, None)

    def _load_all(self) -> Dict[str, Any]:
        """Helper function to load the raw JSON data."""
        with open(self.filename, "r") as f:
            try:
                # Ensure we handle empty file case when clearing memory
                content = f.read()
                if not content:
                    return {}
                f.seek(0)
                return json.load(f)
            except json.JSONDecodeError:
                return {}

    def clear(self) -> str:
        """Clears all data from the memory file."""
        with open(self.filename, "w") as f:
            json.dump({}, f)
        return "Long-term memory has been cleared."