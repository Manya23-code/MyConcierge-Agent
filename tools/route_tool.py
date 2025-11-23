from typing import Dict, Any

class RouteTool:
    """Simulates route planning."""

    def plan_route(self, start: str, end: str) -> Dict[str, Any]:
        """
        Simulate a route plan.
        """
        route = {
            "start": start,
            "end": end,
            "duration": "30 min",
            "transport": "Bus",
            "distance_km": 10
        }
        return route