# # weather_agent.py

# import os
# import json
# import requests
# from dotenv import load_dotenv
# from dataclasses import dataclass

# from langchain.tools import tool, ToolRuntime
# from langchain.chat_models import init_chat_model
# from langchain.agents import create_agent
# from langchain.agents.structured_output import ToolStrategy
# from langgraph.checkpoint.memory import InMemorySaver
# from openai import OpenAI
# import time
# import math
# import traceback
# import openai as _openai_module  # used to check exception class if available


# load_dotenv()

# OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
# client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# # ------------------------------------------------------------
# # 1. Context for runtime
# # ------------------------------------------------------------
# @dataclass
# class Context:
#     user_id: str


# # ------------------------------------------------------------
# # 2. Real Tools (weather + location)
# # ------------------------------------------------------------

# @tool
# def get_weather_for_location(city: str) -> str:
#     """Fetch real weather for a given city using OpenWeatherMap."""
#     try:
#         url = "https://api.openweathermap.org/data/2.5/weather"
#         params = {
#             "q": city,
#             "appid": OPENWEATHER_API_KEY,
#             "units": "metric"
#         }

#         r = requests.get(url, params=params, timeout=5)
#         r.raise_for_status()
#         data = r.json()

#         description = data["weather"][0]["description"]
#         temp = data["main"]["temp"]
#         humidity = data["main"]["humidity"]
#         wind = data["wind"]["speed"]

#         return (
#             f"Weather in {city}: {description}, temperature {temp}°C, "
#             f"humidity {humidity}%, wind {wind} m/s."
#         )

#     except Exception as e:
#         return f"Failed to fetch weather for {city}: {str(e)}"


# @tool
# def get_user_location(runtime: ToolRuntime[Context]) -> str:
#     """Detect user location using IP lookup."""
#     try:
#         r = requests.get("https://ipapi.co/json/", timeout=5)
#         r.raise_for_status()
#         data = r.json()
#         return data.get("city", "Unknown")
#     except:
#         return "Unknown"


# # ------------------------------------------------------------
# # 3. System Prompt
# # ------------------------------------------------------------
# SYSTEM_PROMPT = """
# You are a pun-loving REAL weather forecaster.
# You must use real-time data from tools.

# TOOLS:
# - get_weather_for_location(city)
# - get_user_location()

# RULES:
# 1. If user asks “weather here / outside / my place”, call get_user_location.
# 2. Then call get_weather_for_location(city).
# 3. Your final answer must include puns and real weather details.
# """


# # ------------------------------------------------------------
# # 4. Structured Response Format
# # ------------------------------------------------------------
# @dataclass
# class ResponseFormat:
#     punny_response: str
#     weather_conditions: str | None = None


# # ------------------------------------------------------------
# # 5. Model + Memory + Agent Setup
# # ------------------------------------------------------------
# # Use a smaller variant to avoid hitting TPM quickly. If unavailable, try "gpt-4o-mini" or "gpt-4o-mini-2024".
# model = init_chat_model("gpt-4o-mini", temperature=0)

# checkpointer = InMemorySaver()

# agent = create_agent(
#     model=model,
#     system_prompt=SYSTEM_PROMPT,
#     tools=[get_user_location, get_weather_for_location],
#     context_schema=Context,
#     response_format=ToolStrategy(ResponseFormat),
#     checkpointer=checkpointer
# )


# # ------------------------------------------------------------
# # 6. Run Agent (Demo)
# # ------------------------------------------------------------
# if __name__ == "__main__":
#     config = {"configurable": {"thread_id": "weather-thread-1"}}
#     ctx = Context(user_id="1")

#     print("\nWeather Agent Ready! Ask something like:\n")
#     print("- what's the weather outside?")
#     print("- weather in London")
#     print("- is it raining here?")
#     print("- temperature in Chennai\n")

#     while True:
#         user_msg = input("You: ").strip()
#         if user_msg.lower() in ("exit", "quit"):
#             break

#         response = agent.invoke(
#             {"messages": [{"role": "user", "content": user_msg}]},
#             config=config,
#             context=ctx
#         )

#         print("\nAssistant:")
#         print(response["structured_response"])
#         print("\n----------------------------------------\n")
