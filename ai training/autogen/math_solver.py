#Math Solver with Python Execution
#🎯 Goal: Let the assistant solve math problems by:
#Explaining the reasoning in natural language
#Writing Python code to verify the answer
#Running that code
#Returning the final result

import os
from dotenv import load_dotenv

import autogen
from autogen import AssistantAgent, UserProxyAgent
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

if not OPENAI_API_KEY:
    raise ValueError("Please set OPENAI_API_KEY in your .env file")

# Optional: logging
#autogen.runtime_logging.set_level("INFO")

# LLM config
llm_config = {
    "config_list": [
        {
            "model": OPENAI_MODEL,
            "api_key": OPENAI_API_KEY,
            "api_type": "openai",
        }
    ],
    "temperature": 0.1,
}

# 1. Define an assistant that knows it can use Python for calculations
math_assistant = AssistantAgent(
    name="math_assistant",
    system_message=(
        "You are a precise math assistant. "
        "For any non-trivial calculation, write Python code to compute the result, "
        "then run the code using the available code execution tool. "
        "Explain the steps briefly, and finally give the numeric answer and display it."
    ),
    llm_config=llm_config,
)

# 2. Define a user proxy that CAN execute Python code
user_proxy = UserProxyAgent(
    name="user_proxy",
    human_input_mode="ALWAYS",  # you can approve/inspect if needed
    code_execution_config={
        "work_dir": "code_workspace_math",  # will be auto-created
        "use_docker": False,                # keep it simple for now
    },
)


def main():
    print("=== AutoGen Chapter 3: Math Solver with Code Execution ===")
    print("Ask math questions. Example: 'Compute the sum of squares from 1 to 100'.")
    print("Type 'exit' to quit.\n")

    while True:
        user_q = input("You: ")
        if user_q.lower() in {"exit", "quit"}:
            print("Bye!")
            break

        user_proxy.initiate_chat(
            math_assistant,
            message=user_q,
            max_turns=5,
        )
        print("\n" + "-" * 60 + "\n")


if __name__ == "__main__":
    main()




#Try:
#Compute 12345 * 6789 accurately.
#What is the sum of the first 100 natural numbers?
#Approximate the integral of x^2 from 0 to 10 using Python.
#You’ll see the assistant generate Python code like:

#    result = sum(i*i for i in range(1, 101))
#    print(result)

#Then AutoGen will execute it in code_workspace_math/ and feed result back.

