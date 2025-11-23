import os
import sys
import logging
import uuid 
import asyncio
from typing import Any, Dict 

# --- 1. IMPORT GOOGLE ADK & GEMINI ---
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.sessions import InMemorySessionService  
from google.adk import Runner                         
from google.genai import types as gtypes

# --- 2. IMPORT YOUR TOOLS ---
from tools.flight_tool import FlightTool
from tools.hotel_tool import HotelTool
from tools.activity_tool import ActivityTool
from tools.route_tool import RouteTool
from memory.session_memory import SessionMemory
from memory.long_term_memory import LongTermMemory
from agents.myconcierge_agent import MyConciergeAgent

# --- 3. CONFIGURE LOGGING ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', handlers=[logging.StreamHandler(sys.stdout)])
logger = logging.getLogger(__name__)

# --- 4. GLOBAL INSTANCES & ALIASES ---
session_memory = SessionMemory()
long_term_memory = LongTermMemory()

def save_session_data(key: str, value: Any) -> str:
    return session_memory.save(key, value)

def load_session_data(key: str) -> Any:
    return session_memory.load(key)

def save_longterm_data(key: str, value: Any) -> str:
    return long_term_memory.save(key, value)

def load_longterm_data(key: str) -> Any:
    return long_term_memory.load(key)

# --- 5. MAIN ASYNC FUNCTION (This fixes the Event Loop Error) ---
async def main():
    # Check API Key
    if "GOOGLE_API_KEY" not in os.environ:
        print("\n❌ Error: GOOGLE_API_KEY not found.")
        print("Please set your API key and try again.\n")
        return

    print("🛠️  Initializing Concierge Tools...")

    # Instantiate Tools
    flight_tool = FlightTool()
    hotel_tool = HotelTool()
    activity_tool = ActivityTool()
    route_tool = RouteTool()
    
    old_agent = MyConciergeAgent(
        session_memory=session_memory,
        long_term_memory=long_term_memory,
    )

    # Register Tools
    tools_list = [
        flight_tool.search_flights, flight_tool.best_flight,
        hotel_tool.search_hotels, hotel_tool.best_hotel,
        activity_tool.search_activities, activity_tool.best_activities,
        route_tool.plan_route,
        save_session_data, load_session_data,
        save_longterm_data, load_longterm_data,
        old_agent.refine_itinerary
    ]

    print("🧠 Initializing Gemini AI Agent...")

    try:
        system_instruction_text = (
            "You are a helpful Travel Concierge. You have access to tools for flights, hotels, activities, and memory. "
            "CRITICAL RULES for Tool Use:\n"
            "1. When asked to plan a trip, you MUST call the 'search_flights', 'search_hotels', and 'search_activities' tools.\n"
            "2. Do NOT make up data. Use the exact dictionaries returned by these tools.\n"
            "3. When saving the itinerary to memory using 'save_session_data' or 'save_longterm_data', the 'value' MUST be a structured JSON dictionary/object, NOT a text summary.\n"
            "4. Example of correct save: save_session_data('itinerary', {'flight': {...}, 'hotel': {...}})\n"
            "5. If you don't have enough information (like dates or budget), ask the user nicely."
           
        )

        # Use the model that successfully connected before (even if it 400'd)
        model = Gemini(model="gemini-2.5-flash", system_instruction=system_instruction_text)
        
        agent = LlmAgent(model=model, tools=tools_list, name="ConciergeAgent")
        
        # Setup Runner
        session_service = InMemorySessionService()
        runner = Runner(agent=agent, app_name="concierge_app", session_service=session_service)
        
        user_id = "terminal_user"
        session_id = "terminal_session_1"
        
        # Create Session (Async call inside async main is safe)
        await session_service.create_session(app_name="concierge_app", user_id=user_id, session_id=session_id)
        
        print("\n✅ MyConcierge A2A Agent is Live!")
        print("-------------------------------------------------------")
        print("Type your request below. (Type 'quit' or 'exit' to stop)")
        print("-------------------------------------------------------")

        # --- CHAT LOOP (ASYNC) ---
        # We use aioinput or simple blocking input in a loop. 
        # For simplicity in this script, we use blocking input which pauses the loop safely here.
        while True:
            user_input = await asyncio.to_thread(input, "\n👤 You: ")
            
            if user_input.lower() in ["quit", "exit"]:
                print("👋 Goodbye!")
                break
            
            if not user_input.strip():
                continue

            user_content = gtypes.Content(parts=[gtypes.Part(text=user_input)])

            # Execute the runner asynchronously
            # This prevents the "Event loop is closed" error
            final_response = None
            async for event in runner.run_async(
                user_id=user_id, 
                session_id=session_id, 
                new_message=user_content
            ):
                if hasattr(event, 'is_final_response') and event.is_final_response():
                    final_response = event
            
            if final_response and final_response.content and final_response.content.parts:
                output_text = final_response.content.parts[0].text
            else:
                output_text = "Error: Could not extract agent response."

            print(f"🤖 Agent: {output_text}") 

    except Exception as e:
        print(f"\n⚠️ Error initializing the agent: {e}")
        print("Check your GOOGLE_API_KEY or network connection.")

if __name__ == "__main__":
    # This is the correct entry point for async apps
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Program interrupted.")