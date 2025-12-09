import os
from dotenv import load_dotenv
 
from autogen import UserProxyAgent,AssistantAgent
 
load_dotenv()
 
OPENAI_API_KEY=os.getenv("OPENAI_API_KEY")
OPENAI_MODEL=os.getenv("OPENAI_MODEL","gpt-4o-mini")
 
if not OPENAI_API_KEY:
    raise ValueError("Please set OPENAI_API_KEY in the .env file")
 
llm_config={
    "config_list":[
        {
            "model":OPENAI_MODEL,
            "api_key":OPENAI_API_KEY,
            "api_type":"openai"
        }
    ],
    "temperature":0.3,
}
 
 
assistant=AssistantAgent(
    name="assistant",
    system_message=(
        "You are a helpful AI assistant."
        "Explain things cleatly and concisely for a beginner. "
    ),
    llm_config=llm_config,
)
 
user_proxy=UserProxyAgent(
    name="user_proxy",
    human_input_mode="ALWAYS",
    code_execution_config=False,
)
 
def main():
    print("=== Autogen Basic 2-Agent Conversation Demo ===")
    print(f"Using model: {OPENAI_MODEL}")
    print("Type your question and press Enter.\n")
 
    while True:
        user_input=input("You: ")
        if user_input.lower() in ["exit","quit","q"]:
            print("Exiting.Bye!")
            break
 
        user_proxy.initiate_chat(
            assistant,
            message=user_input,
        )
        print("\n"+"-"*60+"\n")
 
 
if __name__=="__main__":
    main()