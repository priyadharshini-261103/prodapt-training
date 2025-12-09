
import os
from dotenv import load_dotenv
load_dotenv()

from openai import OpenAI

from langchain_openai import ChatOpenAI
### Configure OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


llm=ChatOpenAI(model="gpt-4o")
print(llm)

## Input and get response form LLM

result=llm.invoke("What is generative AI?")
print(result)

### Chatprompt Template
from langchain_core.prompts import ChatPromptTemplate

prompt=ChatPromptTemplate.from_messages(
    [
        ("system","You are an expert AI Engineer. Provide me answers based on the questions"),
        ("user","{input}")
    ]

)
print(prompt)

## chain 
chain=prompt|llm

response=chain.invoke({"input":"Can you tell me about Langsmith?"})
print(response)
print(type(response))

## stroutput Parser

from langchain_core.output_parsers import StrOutputParser
output_parser=StrOutputParser()
chain=prompt|llm|output_parser
