import os
from dotenv import load_dotenv

# Loader de PDF
from langchain_community.document_loaders import PyPDFLoader

# Divisão do texto em blocos
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Embeddings para o modelo OpenAI
from langchain_openai import OpenAIEmbeddings

# Vector Store para armazenar os embeddings
from langchain_community.vectorstores import Chroma

# Modelo de chat OpenAI
from langchain_openai import ChatOpenAI

# Cadeia de consulta de dados
from langchain.chains import RetrievalQA

load_dotenv()

CAMINHO_PDF = "docs/regras_futebol.pdf"

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

#  Carrega o PDF
loader = PyPDFLoader(CAMINHO_PDF)
documents = loader.load()

# Divide os documentos em chunks menores
text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)

chunks = text_splitter.split_documents(documents)

# Inicializa embeddings
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small",
    openai_api_key=OPENAI_API_KEY,
)

# Cria o banco vetorial
vectorstore = Chroma.from_documents(
    documents=chunks, embedding=embeddings, persist_directory="./chroma_regras_futebol"
)

# Cria o retriever
retriever = vectorstore.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 3},
)

# Inicializa o modelo de linguagem
llm = ChatOpenAI(
    model="gpt-4o-mini",
    openai_api_key=OPENAI_API_KEY,
)

# Cria a cadeia RAG
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=retriever,
    return_source_documents=True,
)

pergunta = input("Digite sua pergunta: ")

resposta = qa_chain(pergunta)

print("Pergunta:")
print(pergunta)

print("\nResposta do Agente:")
print(resposta["result"])

print("\nTrechos utilizados como contexto:\n")

for i, doc in enumerate(resposta["source_documents"], start=1):
    print(f"--- Trecho {i} ---")
    print(f"Fonte: {doc.metadata.get('source', "Documento desconhecido")}")
    print(f"Página: {doc.metadata.get('page', 'N/A')}")
    print("Conteúdo:")
    print(doc.page_content)
    print("\n")
