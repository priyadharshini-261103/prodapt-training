# weather_agent.py
# (modified in-place from your original, uses real OpenWeatherMap + ipapi + retrying)

from dotenv import load_dotenv
load_dotenv()  ## loading env vars
import os
import json
import requests
import time
import random
import traceback
from openai import OpenAI
import openai as openai_module  # for RateLimitError detection
from dataclasses import dataclass

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool, ToolRuntime
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents.structured_output import ToolStrategy

### Configure OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ---------- IMPORTANT ----------
# Make sure you set OPENWEATHER_API_KEY in your environment (or .env)
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
if not OPENWEATHER_API_KEY:
    raise RuntimeError("OPENWEATHER_API_KEY not set. Please set it in your environment or .env file.")
# --------------------------------

# Define system prompt
SYSTEM_PROMPT = """You are an expert weather forecaster, who speaks in puns.

You have access to two tools:

- get_weather_for_location: use this to get the weather for a specific location (real-time via OpenWeatherMap)
- get_user_location: use this to get the user's location (IP-based via ipapi.co)

If a user asks you for the weather, make sure you know the location. If you can tell from the question that they mean wherever they are, use the get_user_location tool to find their location.
When producing the final answer, be punny and include the weather summary returned by the tools.
"""

# Define context schema
@dataclass
class Context:
    """Custom runtime context schema."""
    user_id: str

# Define tools (real implementations)

@tool
def get_weather_for_location(city: str) -> str:
    """Get weather for a given city using OpenWeatherMap (real-time)."""
    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": city,
            "appid": OPENWEATHER_API_KEY,
            "units": "metric"
        }
        r = requests.get(url, params=params, timeout=8)
        r.raise_for_status()
        data = r.json()

        # Extract human-friendly fields
        name = data.get("name") or city
        country = data.get("sys", {}).get("country", "")
        weather = (data.get("weather") or [{}])[0].get("description", "No description")
        temp = data.get("main", {}).get("temp")
        feels_like = data.get("main", {}).get("feels_like")
        humidity = data.get("main", {}).get("humidity")
        wind = data.get("wind", {}).get("speed")

        summary = (
            f"{name}{(', ' + country) if country else ''}: {weather}. "
            f"Temp {temp}°C, feels like {feels_like}°C. Humidity {humidity}%. Wind {wind} m/s."
        )

        # Keep returned string compact (to limit token usage)
        return summary

    except requests.HTTPError as he:
        try:
            # try to show API error message
            return f"Failed to fetch weather for {city}: HTTP {r.status_code} - {r.json()}"
        except Exception:
            return f"Failed to fetch weather for {city}: {str(he)}"
    except Exception as e:
        return f"Failed to fetch weather for {city}: {str(e)}"


@tool
def get_user_location(runtime: ToolRuntime[Context]) -> str:
    """Retrieve user location based on runtime context or fall back to IP-based lookup."""
    # If runtime includes a user id that maps to a known location, you could use it.
    try:
        user_id = runtime.context.user_id
        # example deterministic mapping (you can customize)
        if user_id == "1":
            # for demo purposes; remove if you always want IP lookup
            return "Florida"
        # otherwise fall back to ipapi
    except Exception:
        # proceed to ip lookup
        pass

    try:
        r = requests.get("https://ipapi.co/json/", timeout=6)
        r.raise_for_status()
        d = r.json()
        city = d.get("city")
        region = d.get("region")
        country = d.get("country_name")
        # Return a compact city string; model can choose to call weather with city + country if needed
        if city and country:
            return f"{city}, {country}"
        if city:
            return city
        if region and country:
            return f"{region}, {country}"
        return "Unknown"
    except Exception:
        return "Unknown"


# Configure model (use a lighter model to reduce tokens-per-minute usage)
# If gpt-4o-mini isn't available in your account, choose another small model you have.
model = init_chat_model( "gpt-5.1", temperature=0 )

# Define response format
@dataclass
class ResponseFormat:
    """Response schema for the agent."""
    # A punny response (always required)
    punny_response: str
    # Any interesting information about the weather if available
    weather_conditions: str | None = None

# Set up memory
checkpointer = InMemorySaver()

# Create agent
agent = create_agent(
    model=model,
    system_prompt=SYSTEM_PROMPT,
    tools=[get_user_location, get_weather_for_location],
    context_schema=Context,
    response_format=ToolStrategy(ResponseFormat),
    checkpointer=checkpointer
)

# Retry wrapper for agent.invoke to handle rate-limit retries
def invoke_agent_with_retries(agent, payload, config, context, max_retries=5, initial_delay=0.6):
    delay = initial_delay
    for attempt in range(1, max_retries + 1):
        try:
            return agent.invoke(payload, config=config, context=context)
        except Exception as e:
            # Detect OpenAI rate limit (class or message)
            is_rate_limit = False
            try:
                if hasattr(openai_module, "RateLimitError") and isinstance(e, getattr(openai_module, "RateLimitError")):
                    is_rate_limit = True
            except Exception:
                pass
            if not is_rate_limit:
                # message-inspection fallback
                msg = str(e).lower()
                if "rate limit" in msg or "rate_limit" in msg or "429" in msg:
                    is_rate_limit = True

            if not is_rate_limit:
                # Not a rate limit; re-raise so calling code sees actual error
                raise

            # If rate-limited, retry with exponential backoff + jitter
            if attempt == max_retries:
                print(f"[ERROR] Rate-limited after {attempt} attempts. Raising last error.")
                traceback.print_exception(type(e), e, e.__traceback__)
                raise
            sleep_for = delay * (1 + random.uniform(0.0, 0.6))
            print(f"[WARN] Rate limited (attempt {attempt}/{max_retries}). Sleeping {sleep_for:.2f}s then retrying...")
            time.sleep(sleep_for)
            delay *= 2.0  # exponential backoff


# Run agent
if __name__ == "__main__":
    # `thread_id` is a unique identifier for a conversation.
    config = {"configurable": {"thread_id": "1"}, "max_tokens": 300}
    ctx = Context(user_id="1")

    print("\nWeather Agent Ready! Ask something like:\n")
    print("- what's the weather outside?")
    print("- weather in London")
    print("- is it raining here?")
    print("- temperature in Chennai\n")

    while True:
        try:
            user_msg = input("You: ").strip()
            if not user_msg:
                continue
            if user_msg.lower() in ("exit", "quit"):
                break

            payload = {"messages": [{"role": "user", "content": user_msg}]}

            # Use the retry helper so transient rate limits are handled
            response = invoke_agent_with_retries(agent, payload, config, ctx)

            # The agent returns a structured_response (dataclass-like) in many langchain versions.
            # Print whatever is present (structured_response or other keys).
            print("\nAssistant:")
            if isinstance(response, dict):
                # Most likely place for the user-facing content:
                if "structured_response" in response:
                    print(response["structured_response"])
                elif "assistant_text" in response:
                    print(response["assistant_text"])
                else:
                    # fallback: pretty-print the whole response so we can inspect
                    print(response)
            else:
                # object-like; try to access attribute
                try:
                    sr = getattr(response, "structured_response", None)
                    if sr:
                        print(sr)
                    else:
                        # last resort: show repr
                        print(repr(response)[:2000])
                except Exception:
                    print(repr(response)[:2000])

            print("\n----------------------------------------\n")

        except KeyboardInterrupt:
            print("\nExiting.")
            break
        except Exception as e:
            print("[ERROR] Exception in main loop:", e)
            traceback.print_exc()
            # continue to allow retries / another try
            continue
