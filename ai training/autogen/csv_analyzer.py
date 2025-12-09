import os
from dotenv import load_dotenv

from autogen import AssistantAgent, UserProxyAgent

# Load env
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

if not OPENAI_API_KEY:
    raise ValueError("Please set OPENAI_API_KEY in your .env file")

# LLM config
llm_config = {
    "config_list": [
        {
            "model": OPENAI_MODEL,
            "api_key": OPENAI_API_KEY,
            "api_type": "openai",
        }
    ],
    "temperature": 0.3,
}

# Workspace for file analysis
WORK_DIR = "csv_workspace"
os.makedirs(WORK_DIR, exist_ok=True)

# IMPORTANT: place your CSV file path here
# We'll copy it into the workspace for safety.
SOURCE_CSV_PATH = os.path.join("data", "samplep_sales.csv")
TARGET_CSV_PATH = os.path.join(WORK_DIR, "sample_sales.csv")

# Ensure CSV is available in workspace
if os.path.exists(SOURCE_CSV_PATH):
    # Copy file into workspace
    import shutil
    shutil.copy2(SOURCE_CSV_PATH, TARGET_CSV_PATH)
else:
    print(f"WARNING: {SOURCE_CSV_PATH} not found. Create it first.")

code_execution_config = {
    "work_dir": WORK_DIR,
    "use_docker": False,
}

# Assistant that knows how to analyze CSV via Python
csv_assistant = AssistantAgent(
    name="csv_assistant",
    system_message=(
        "You are a data analyst assistant.\n"
        "You have access to a Python environment with pandas installed.\n"
        "The user will refer to CSV files that are present in the working directory.\n"
        "When you need to inspect or analyze data, write Python code inside a "
        "```python``` code block to:\n"
        "  - load the CSV using pandas\n"
        "  - compute summaries, groupby, stats, etc.\n"
        "After getting the results, explain them in clear English.\n"
        "If you get an error, inspect it and fix your code in a new code block."
    ),
    llm_config=llm_config,
)

user_proxy = UserProxyAgent(
    name="user_proxy",
    human_input_mode="TERMINATE",
    code_execution_config=code_execution_config,
)


def main():
    print("=== AutoGen Chapter 3: CSV Analyzer Agent ===")
    print(f"Workspace: {WORK_DIR}")
    print(f"CSV in workspace: {TARGET_CSV_PATH}")
    print("Example questions:")
    print("  - What is the total sales by region?")
    print("  - What is the average daily sales?")
    print("  - Which day had the highest total sales?")
    print()

    while True:
        q = input("Your CSV question (or 'exit'): ")
        if q.strip().lower() in {"exit", "quit"}:
            break

        # Construct prompt telling the agent which file to use
        message = (
            "You have a CSV file named 'sample_sales.csv' in your current directory.\n"
            "Use Python (pandas) to answer the question below.\n\n"
            f"Question: {q}"
        )

        user_proxy.initiate_chat(
            recipient=csv_assistant,
            message=message,
            max_turns=6,
        )
        print("\n" + "-" * 60 + "\n")


if __name__ == "__main__":
    main()

#################################################################

#Ask:
#“What is the total sales by region?”
#“Which date has the highest sales in the North region?”
#You should see:
#A Python code block using pandas.read_csv("sample_sales.csv")
#AutoGen runs it in csv_workspace
#Assistant explains your data in plain English
