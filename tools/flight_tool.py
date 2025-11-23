# tools/flight_tool.py
from typing import List, Dict, Any

class FlightTool:
    """Simulates flight search and comparison."""

    def search_flights(self, origin: str, destination: str, date: str) -> List[Dict[str, Any]]:
        """
        Simulate fetching flight options.
        Returns a list of flight dictionaries.
        """
        flights = [
            {"airline": "AirA", "price": 500, "duration": "8h", "departure": "10:00", "arrival": "18:00"},
            {"airline": "AirB", "price": 450, "duration": "9h", "departure": "12:00", "arrival": "21:00"},
            {"airline": "AirC", "price": 550, "duration": "7h 30m", "departure": "08:00", "arrival": "15:30"},
        ]
        # In real case, this would be an API call
        return flights

    def best_flight(self, flights: List[Dict[str, Any]], criteria: str = "price") -> Dict[str, Any]:
        """
        Selects the best flight based on a criteria.
        Default is lowest price.
        """
        # We use .get() here to prevent errors if the criteria isn't found
        return min(flights, key=lambda x: x.get(criteria, float('inf')))
