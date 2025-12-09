from typing import TypedDict
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv
from openai import OpenAI
import os
 
# Load your .env file
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
 
 
# 1️⃣ Define the state structure
class QAState(TypedDict):
    question: str
    answer: str
 
 
# 2️⃣ Node function
def generate_answer(state: QAState):
    question = state["question"]
 
    # OpenAI call
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": question}]
    )
 
    ai_answer = response.choices[0].message.content
 
    return {"answer": ai_answer}
 
 
# 3️⃣ Build the graph
workflow = StateGraph(QAState)
 
# 4️⃣ Add node
workflow.add_node("answer_node", generate_answer)
 
# 5️⃣ Set entry & exit
workflow.set_entry_point("answer_node")
workflow.add_edge("answer_node", END)
 
# 6️⃣ Compile
app = workflow.compile()
 
 
# 7️⃣ Run
if __name__ == "__main__":
    result = app.invoke({"question": "Explain what LangGraph is in simple words."})
    print(result)
 