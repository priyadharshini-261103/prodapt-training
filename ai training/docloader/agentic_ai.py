import os
from dotenv import load_dotenv

# Load .env variables
load_dotenv()

# -----------------------------
# OpenAI Client Initialization
# -----------------------------
from openai import OpenAI

openai_api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=openai_api_key)

# -----------------------------
# Groq Client Initialization
# -----------------------------
from groq import Groq

groq_api_key = os.getenv("GROQ_API_KEY")
groq_client = Groq(api_key=groq_api_key)

print("OpenAI and Groq clients initialized successfully!")

response = groq_client.chat.completions.create(
    model="qwen/qwen3-32b",
    messages=[{"role": "user", "content": "Hi Groq!"}],
)

print(response.choices[0].message)


response = client.chat.completions.create(
    model="gpt-4.1",
    messages=[{"role": "user", "content": "Hello!"}],
)

print(response.choices[0].message)

from langchain_community.document_loaders import WebBaseLoader
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

urls=[
    "https://langchain-ai.github.io/langgraph/tutorials/introduction/",
    "https://langchain-ai.github.io/langgraph/tutorials/workflows/",
    "https://langchain-ai.github.io/langgraph/how-tos/map-reduce/"
]

docs=[WebBaseLoader(url).load() for url in urls]
#docs

docs_list = [item for sublist in docs for item in sublist]

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000, chunk_overlap=100
)

doc_splits = text_splitter.split_documents(docs_list)

## Add alll these text to vectordb

vectorstore=FAISS.from_documents(
    documents=doc_splits,
    embedding=OpenAIEmbeddings()
)


retriever=vectorstore.as_retriever()
result= retriever.invoke("what is langgraph")
print(result)
## Retriever To Retriever Tools
from langchain.tools.retriever import create_retriever_tool
from langchain.agents import create_retriever_tool
from langchain_core.tools import create_retriever_tool

retriever_tool=create_retriever_tool(
    retriever,
    "retriever_vector_db_blog",
    "Search and run information about Langgraph"
)

print(retriever_tool)
