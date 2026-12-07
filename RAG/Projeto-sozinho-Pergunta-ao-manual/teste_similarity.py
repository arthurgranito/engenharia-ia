import os
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

PERSIST_DIRECTORY = "./faiis_db"

EMBEDDING_MODEL = "text-embedding-3-small"

embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL, openai_api_key=OPENAI_API_KEY)

pergunta = input("Digite sua pergunta:")

faiss = FAISS.load_local(
    PERSIST_DIRECTORY, embeddings, allow_dangerous_deserialization=True
)

resultados = faiss.similarity_search_with_score(pergunta, k=8)

for doc, score in resultados:
    print(f"{score:.3f} | {doc.metadata['documento']} | p. {doc.metadata['page'] + 1}")
    print(doc.page_content)
    print('-' * 40)
