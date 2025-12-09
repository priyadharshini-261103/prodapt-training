
from dotenv import load_dotenv
load_dotenv()  

from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableLambda, RunnableMap
from langchain_core.runnables import Runnable
from langchain_openai import ChatOpenAI
import os
from openai import OpenAI


client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


sentiment_runnable = RunnableLambda(
    lambda inp: "Positive" if "good" in inp["text"].lower() else "Negative"
)


prompt = PromptTemplate.from_template("Summarize this: {text}")
model = ChatOpenAI()  
summarization_runnable = prompt | model  


pipeline = RunnableMap({
    "sentiment": sentiment_runnable,
    "summary": summarization_runnable
})


feedback = "The product quality is really good and exceeded expectations."
result = pipeline.invoke({"text": feedback})

print(result)
