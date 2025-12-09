import os
from dotenv import load_dotenv
load_dotenv()
from openai import OpenAI
### Configure OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

from langchain_openai import OpenAIEmbeddings
from langchain_community.document_loaders import PyPDFLoader

file_path = "nke-10k-2023.pdf"
loader = PyPDFLoader(file_path)

docs = loader.load()

print(len(docs))#107

print(f"{docs[0].page_content[:200]}\n")
print(docs[0].metadata)


from langchain_text_splitters import RecursiveCharacterTextSplitter

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000, chunk_overlap=200, add_start_index=True
)
all_splits = text_splitter.split_documents(docs)

embeddings = OpenAIEmbeddings(model="text-embedding-3-large")

vector_1 = embeddings.embed_query(all_splits[0].page_content)
vector_2 = embeddings.embed_query(all_splits[1].page_content)

assert len(vector_1) == len(vector_2)
print(f"Generated vectors of length {len(vector_1)}\n")
print(vector_1[:10])
# Vecotr Stores
#from langchain_chroma import Chroma
from langchain_chroma import Chroma

vector_store = Chroma(embedding_function=embeddings)
#Having instantiated our vector store, we can now index the documents.
ids = vector_store.add_documents(documents=all_splits)

#Usage
results = vector_store.similarity_search(
    "How many distribution centers does Nike have in the US?"
)

print(results[0])

#Return Scores
# Note that providers implement different scores; the score here
# is a distance metric that varies inversely with similarity.

results = vector_store.similarity_search_with_score("What was Nike's revenue in 2023?")
doc, score = results[0]
print(f"Score: {score}\n")
print(doc)

#Return documents based on similarity to an embedded query:
embedding = embeddings.embed_query("How were Nike's margins impacted in 2023?")

results = vector_store.similarity_search_by_vector(embedding)
print(results[0])


#Retrievers
from typing import List

from langchain_core.documents import Document
from langchain_core.runnables import chain


@chain
def retriever(query: str) -> List[Document]:
    return vector_store.similarity_search(query, k=1)


retriever.batch(
    [
        "How many distribution centers does Nike have in the US?",
        "When was Nike incorporated?",
    ],
)       
