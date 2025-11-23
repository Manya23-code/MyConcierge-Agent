from typing import Dict, Any, Optional, Union
import datetime
import json  # Necessary for parsing text data

# Import your tools
from tools.flight_tool import FlightTool
from tools.hotel_tool import HotelTool
from tools.activity_tool import ActivityTool
from tools.route_tool import RouteTool
from memory.session_memory import SessionMemory
from memory.long_term_memory import LongTermMemory
from observability.logger import Logger
from evaluation.evaluator import Evaluator

class MyConciergeAgent:
    """A fully featured concierge agent for travel planning."""

    def __init__(
        self, 
        flight_tool: Optional[FlightTool] = None,
        hotel_tool: Optional[HotelTool] = None,
        activity_tool: Optional[ActivityTool] = None,
        route_tool: Optional[RouteTool] = None,
        session_memory: Optional[SessionMemory] = None,
        long_term_memory: Optional[LongTermMemory] = None
    ):
        # Initialize tools (use passed instances if available, otherwise create new ones)
        self.flight_tool = flight_tool if flight_tool else FlightTool()
        self.hotel_tool = hotel_tool if hotel_tool else HotelTool()
        self.activity_tool = activity_tool if activity_tool else ActivityTool()
        self.route_tool = route_tool if route_tool else RouteTool()
        
        # Shared Memory (Crucial for A2A: allows sharing memory with the LLM)
        self.memory = session_memory if session_memory else SessionMemory()
        self.long_term_memory = long_term_memory if long_term_memory else LongTermMemory()
        
        # Logger & Evaluator
        self.logger = Logger()
        self.evaluator = Evaluator()

    # -----------------------------
    # Planning the trip
    # -----------------------------
    def plan_trip(self, destination: str, start_date: str, end_date: str, budget: int) -> Dict[str, Any]:
        self.logger.log(f"Planning trip to {destination} from {start_date} to {end_date} with budget ${budget}")
        
        # Step 1: Flights
        flights = self.flight_tool.search_flights(origin="HomeCity", destination=destination, date=start_date)
        best_flight = self.flight_tool.best_flight(flights)
        self.logger.log(f"Selected flight: {best_flight}")
        self.memory.save("flight", best_flight)
        
        # Step 2: Hotels
        hotels = self.hotel_tool.search_hotels(city=destination, check_in=start_date, check_out=end_date)
        best_hotel = self.hotel_tool.best_hotel(hotels)
        self.logger.log(f"Selected hotel: {best_hotel}")
        self.memory.save("hotel", best_hotel)
        
        # Step 3: Activities
        activities = self.activity_tool.search_activities(city=destination, date=start_date)
        top_activities = self.activity_tool.best_activities(activities)
        self.logger.log(f"Selected activities: {top_activities}")
        self.memory.save("activities", top_activities)
        
        # Step 4: Generate itinerary
        itinerary = {
            "destination": destination,
            "dates": {"start": start_date, "end": end_date},
            "flight": best_flight,
            "hotel": best_hotel,
            "activities": top_activities
        }
        
        # Save itinerary to session memory
        self.memory.save("itinerary", itinerary)

        # -----------------------------
        # SAVE TO LONG-TERM MEMORY
        # -----------------------------
        self.long_term_memory.save("last_itinerary", itinerary)
        self.long_term_memory.save("last_destination", destination)
        self.long_term_memory.save("preferences", {
            "budget": budget,
            "city": destination,
            "travel_dates": {"start": str(start_date), "end": str(end_date)}
        })
        self.logger.log("Long-term memory updated successfully")

        # -----------------------------
        # EVALUATION STEP
        # -----------------------------
        evaluation = self.evaluator.evaluate_itinerary(itinerary)
        self.memory.save("evaluation", evaluation)
        self.logger.log(f"Evaluation completed: Score {evaluation['score']}")

        return itinerary

    # -----------------------------
    # Refine trip (loop agent)
    # -----------------------------
    def refine_itinerary(self) -> Optional[Union[Dict[str, Any], str]]:
        """
        Refines the itinerary currently stored in session memory.
        """
        itinerary = self.memory.load("itinerary")
        
        if not itinerary:
            self.logger.log("No itinerary found. Please plan a trip first.")
            return "No itinerary found to refine."

        # --- SAFETY FIX: Handle stringified JSON or Text ---
        # This prevents the 'str object has no attribute get' error
        if isinstance(itinerary, str):
            self.logger.log("Itinerary found as string. Attempting to parse...")
            try:
                itinerary = json.loads(itinerary)
            except json.JSONDecodeError:
                self.logger.log("Error: Itinerary is unstructured text. Cannot refine programmatically.")
                return "The saved itinerary is just text, so I cannot refine it automatically. Please plan a new trip using the tool first."
        
        if not isinstance(itinerary, dict):
             return "Invalid itinerary format found in memory."
        # ---------------------------------------------------
        
        self.logger.log("Refining itinerary for better experience...")
        
        # Example refinement: adjust activity prices if over budget
        budget = 1500  # simulation
        
        # Calculate total cost safely with .get()
        flight_price = itinerary.get("flight", {}).get("price", 0)
        hotel_price = itinerary.get("hotel", {}).get("price_per_night", 0) * 3
        activities = itinerary.get("activities", [])
        
        # Handle cases where activities might not be a list
        if not isinstance(activities, list):
            activities = []

        activity_cost = sum(act.get("price", 0) for act in activities)
        
        total_cost = flight_price + hotel_price + activity_cost
        
        if total_cost > budget:
            self.logger.log("Total cost exceeds budget. Selecting cheaper activities...")
            # Sort by price and keep only the cheapest one
            if activities:
                itinerary["activities"] = sorted(activities, key=lambda x: x.get("price", 0))[:1]
        
        # Save refined itinerary
        self.memory.save("itinerary", itinerary)

        # Save refinement to long-term memory as well
        self.long_term_memory.save("last_refined_itinerary", itinerary)
        self.logger.log("Refined itinerary saved to long-term memory")

        return itinerary