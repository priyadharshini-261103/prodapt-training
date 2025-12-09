#Goal: A StudentAgent asks questions, 
#a TeacherAgent explains, and you (human) can observe or start the topic.
import os
from dotenv import load_dotenv

import logging
import autogen
from autogen import AssistantAgent, UserProxyAgent

# Load .env
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("Please set OPENAI_API_KEY in .env")

# Optional: set logging level
#autogen.runtime_logging.set_level("INFO")
# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# LLM configs
teacher_llm_config = {
    "config_list": [
        {
            "model": os.getenv("OPENAI_MODEL", "gpt-4o"),  # teacher uses better model
            "api_key": OPENAI_API_KEY,
            "api_type": "openai",
        }
    ],
    "temperature": 0.2,
}

student_llm_config = {
    "config_list": [
        {
            "model": "gpt-4o-mini",  # cheaper model for student
            "api_key": OPENAI_API_KEY,
            "api_type": "openai",
        }
    ],
    "temperature": 0.5,
}

# Define the teacher agent
teacher = AssistantAgent(
    name="teacher",
    system_message=(
        "You are a patient and clear teacher. "
        "Explain complex topics in simple terms with structured steps and examples. "
        "Always check if the student understood at the end."
    ),
    llm_config=teacher_llm_config,
)

# Define the student agent
student = AssistantAgent(
    name="student",
    system_message=(
        "You are a curious beginner student. "
        "Ask questions when you don't understand something. "
        "Try to summarize what you learned in your own words."
    ),
    llm_config=student_llm_config,
)

# Define the user proxy (you) – to kick off or intervene
user_proxy = UserProxyAgent(
    name="user_proxy",
    human_input_mode="ALWAYS",   # you can reply during conversation if needed
    code_execution_config=False,
)


def main():
    print("=== AutoGen Chapter 2: Teacher–Student Multi-Agent Demo ===")
    topic = input("Enter a topic you want the teacher to explain to the student: ")

    # Start a conversation between student and teacher, initiated by user_proxy
    user_proxy.initiate_chat(
        recipient=teacher,
        message=(
            f"You are teaching a beginner student about: {topic}.\n"
            f"Start by giving a simple overview, then ask the student a question "
            f"to check their understanding."
        ),
        # `max_turns` controls how long the conversation runs
        max_turns=6,
        # let the teacher know the student is also there
        summary_method="last_msg",
        # we can pass other agents via `summary_args` in some patterns,
        # but the simpler way is to manually route messages below if needed.
    )

    # After the first interaction, we can continue the student asking teacher.
    # But often, AutoGen can handle multi-agent conversations by specifying participants.
    print("\nConversation finished. You can re-run the script for another topic.\n")


if __name__ == "__main__":
    main()
