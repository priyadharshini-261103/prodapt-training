import os
from dotenv import load_dotenv
load_dotenv()
from openai import OpenAI
client=OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
from langchain_openai import OpenAIEmbeddings
from langchain_community.document_loaders import PyPDFLoader
filepath="nke-10k-2023.pdf"
loader=PyPDFLoader(filepath)
docs=loader.load()
print(len(docs))
print(f"{docs[0].page_content[:200]}\n")
print(docs[0].metadata)
from langchain_text_splitters import RecursiveCharacterTextSplitter
text_splitter=RecursiveCharacterTextSplitter(
    chunk_size=1000, chunk_overlap=200, add_start_index=True
)
all_splits=text_splitter.split_documents(docs)
print(len(all_splits))
embeddings=OpenAIEmbeddings(model="text-embedding-3-large")
vector_1=embeddings.embed_query(all_splits[0].page_content)
vector_2=embeddings.embed_query(all_splits[1].page_content)
assert len(vector_1)==len(vector_2)
print(f"Generated vectors of length {len(vector_1)}\n")
print(vector_1[:10])
