# tools/activity_tool.py
from typing import List, Dict, Any

class ActivityTool:
    """Simulates activity search and recommendations."""

    def search_activities(self, city: str, date: str) -> List[Dict[str, Any]]:
        """
        Simulate fetching activities.
        Returns a list of activity dictionaries.
        """
        activities = [
            {"name": "City Tour", "duration": "3h", "price": 50},
            {"name": "Museum Visit", "duration": "2h", "price": 30},
            {"name": "Boat Ride", "duration": "4h", "price": 70},
        ]
        return activities

    def best_activities(self, activities: List[Dict[str, Any]], top_n: int = 2) -> List[Dict[str, Any]]:
        """
        Returns top N activities sorted by price (ascending)
        """
        return sorted(activities, key=lambda x: x["price"])[:top_n]
