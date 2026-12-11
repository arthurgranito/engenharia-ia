from dotenv import load_dotenv
import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import InMemoryVectorStore
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

openai_api_key = os.getenv("OPENAI_API_KEY")

documento = TextLoader("docs/GTB_gold_Nov23.txt", encoding="utf-8").load()

splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)

pedacos = splitter.split_documents(documento)

embeddings_model = OpenAIEmbeddings()

vectorstore = InMemoryVectorStore.from_documents(
    documents=pedacos, embedding=embeddings_model
)

retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

query = "Como devo proceder caso tenha um item comprado roubado?"

similar_chunks = retriever.invoke(query)

similar_texts = [pedaco.page_content for pedaco in similar_chunks]

prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "Responda usando exclusivamente os conteúdos fornecidos. \n\nContexto:\n{contexto}",
        ),
        ("human", "{query}"),
    ]
)

modelo = ChatOpenAI(model="gpt-4o-mini", temperature=0.2, api_key=openai_api_key)

cadeia = prompt | modelo | StrOutputParser()

trechos = retriever.invoke(query)

contexto = "\n\n".join(trecho.page_content for trecho in trechos)

print(cadeia.invoke({"query": query, "contexto": contexto}))


