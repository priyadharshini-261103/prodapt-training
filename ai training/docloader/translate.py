import os
from dotenv import load_dotenv
load_dotenv()

import openai
openai.api_key=os.getenv("OPENAI_API_KEY")

groq_api_key=os.getenv("GROQ_API_KEY")
#groq_api_key
from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
model=ChatGroq(model="openai/gpt-oss-20b",groq_api_key=groq_api_key)
#model

from langchain_core.messages import HumanMessage,SystemMessage

messages=[
    SystemMessage(content="Translate the following from English to French"),
    HumanMessage(content="Hello How are you?")
]

result=model.invoke(messages)
#print(result)   

from langchain_core.output_parsers import StrOutputParser
parser=StrOutputParser()
parser.invoke(result)
### Using LCEL- chain the components
chain=model|parser
chain.invoke(messages)
### Prompt Templates
from langchain_core.prompts import ChatPromptTemplate

generic_template="Trnaslate the following into {language}:"

prompt=ChatPromptTemplate.from_messages(
    [("system",generic_template),("user","{text}")]
)
result=prompt.invoke({"language":"French","text":"Hello"})
result.to_messages()
#print(result.to_messages())

##Chaining together components with LCEL
chain=prompt|model|parser
result=chain.invoke({"language":"French","text":"Hello"})
print(result)
