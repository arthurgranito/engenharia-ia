from pathlib import Path
from dotenv import load_dotenv
import os
from langchain_community.document_loaders import DirectoryLoader
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS, InMemoryVectorStore
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from langchain_experimental.text_splitter import SemanticChunker
from langchain_pinecone import PineconeVectorStore
from pinecone import Pinecone

load_dotenv()

PERSIST_DIRECTORY = "./chroma_db"

openai_api_key = os.getenv("OPENAI_API_KEY")

documentos = DirectoryLoader("docs", glob="*.pdf").load()

# token_splitter = CharacterTextSplitter.from_tiktoken_encoder(
#     encoding_name="cl100k_base", chunk_size=1000, chunk_overlap=100
# )

# token_pedacos = token_splitter.split_documents(documentos)

# print(len(token_pedacos))

embeddings_model = OpenAIEmbeddings()

semantic_openai_splitter = SemanticChunker(OpenAIEmbeddings())

semantic_openai_pedacos = semantic_openai_splitter.split_documents(documentos)

# vectorstore = InMemoryVectorStore.from_documents(
#     documents=semantic_openai_pedacos, embedding=embeddings_model
# )

# vectorstore = FAISS.from_documents(
#     documents=semantic_openai_pedacos,
#     embedding=embeddings_model,
# )

if Path(PERSIST_DIRECTORY).exists():
    vectorstore = Chroma(
        embedding_function=embeddings_model, persist_directory=PERSIST_DIRECTORY
    )
else:
    vectorstore = Chroma.from_documents(
        documents=semantic_openai_pedacos,
        embedding=embeddings_model,
        persist_directory=PERSIST_DIRECTORY,
    )

# retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

# query = "Como devo proceder caso tenha um item comprado roubado?"

# similar_chunks = retriever.invoke(query)

# similar_texts = [pedaco.page_content for pedaco in similar_chunks]

# prompt = ChatPromptTemplate.from_messages(
#     [
#         (
#             "system",
#             "Responda usando exclusivamente os conteúdos fornecidos. \n\nContexto:\n{contexto}",
#         ),
#         ("human", "{query}"),
#     ]
# )

# modelo = ChatOpenAI(model="gpt-4o-mini", temperature=0.2, api_key=openai_api_key)

# cadeia = prompt | modelo | StrOutputParser()

# trechos = retriever.invoke(query)

# contexto = "\n\n".join(trecho.page_content for trecho in trechos)

# print(cadeia.invoke({"query": query, "contexto": contexto}))
