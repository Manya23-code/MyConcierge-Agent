from typing import List, Dict, Any

class HotelTool:
    """Simulates hotel search and comparison."""

    def search_hotels(self, city: str, check_in: str, check_out: str) -> List[Dict[str, Any]]:
        """
        Simulate fetching hotel options.
        Returns a list of hotel dictionaries.
        """
        hotels = [
            {"name": "Hotel Alpha", "price_per_night": 120, "rating": 4.5},
            {"name": "Hotel Beta", "price_per_night": 100, "rating": 4.0},
            {"name": "Hotel Gamma", "price_per_night": 150, "rating": 4.8},
        ]
        return hotels

    def best_hotel(self, hotels: List[Dict[str, Any]], criteria: str = "price_per_night") -> Dict[str, Any]:
        """
        Selects the best hotel based on a criteria.
        Default is lowest price.
        """
        # Use .get() to ensure the code doesn't crash if the criteria is missing
        return min(hotels, key=lambda x: x.get(criteria, float('inf')))