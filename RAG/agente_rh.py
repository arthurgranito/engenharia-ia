import os
import streamlit as st
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import PromptTemplate

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

PERSIST_DIRECTORY = "./chroma_rh"

EMBEDDING_MODEL = "text-embedding-3-small"

LLM_MODEL = "gpt-4o-mini"


@st.cache_data
def carregar_documentos():
    caminhos = [
        "docs/politica_ferias.pdf",
        "docs/politica_home_office.pdf",
        "docs/codigo_conduta.pdf",
    ]

    documentos = []

    for caminho in caminhos:
        loader = PyPDFLoader(caminho)

        docs = loader.load()

        for doc in docs:
            doc.metadata["documento"] = caminho

        documentos.extend(docs)

    return documentos


def gerar_chunks(documentos):
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)

    return splitter.split_documents(documentos)


def enriquecer_chunks(chunks):
    for chunk in chunks:
        texto = chunk.page_content.lower()

        if "férias" in texto:
            chunk.metadata["categoria"] = "ferias"
        elif "home office" in texto or "remoto" in texto:
            chunk.metadata["categoria"] = "home_office"
        elif "conduta" in texto or "ética" in texto:
            chunk.metadata["categoria"] = "conduta"
        else:
            chunk.metadata["categoria"] = "geral"

    return chunks


@st.cache_resource
def criar_vectorstore(_chunks):
    embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL, openai_api_key=OPENAI_API_KEY)

    vectorstore = Chroma.from_documents(
        documents=_chunks, embedding=embeddings, persist_directory=PERSIST_DIRECTORY
    )

    return vectorstore


def rerank_documentos(pergunta, documentos, llm):
    prompt_rerank = PromptTemplate(
        input_variables=["pergunta", "texto"],
        template="""
        Você é um especialista em políticas internas de RH.

        Pergunta do usuário:
        {pergunta}

        Trecho do documento:
        {texto}

        Avalie a relevância desse trecho para responder a pergunta.
        Responda apenas com um número de 0 a 10.
        """,
    )

    documentos_com_score = []

    for doc in documentos:
        resposta_score = llm.invoke(
            prompt_rerank.format(pergunta=pergunta, texto=doc.page_content)
        ).content

        try:
            score = float(resposta_score.strip())
        except (ValueError, AttributeError):
            score = 0

        documentos_com_score.append((score, doc))

    documentos_ordenados = sorted(
        documentos_com_score, key=lambda x: x[0], reverse=True
    )

    return [doc for _, doc in documentos_ordenados]


def responder_pergunta(pergunta, vectorstore):
    llm = ChatOpenAI(model=LLM_MODEL, temperature=0)

    documentos_recuperados = vectorstore.similarity_search(pergunta, k=8)

    documentos_rerankeados = rerank_documentos(pergunta, documentos_recuperados, llm)

    contexto_final = documentos_rerankeados[:4]

    contexto_texto = "\n\n".join([doc.page_content for doc in contexto_final])

    prompt_final = f"""
    Você é um agente de RH corporativo.
    Responda APENAS com base nas políticas internas abaixo.
    
    Contexto:
    {contexto_texto}
    
    Pergunta:
    {pergunta}
    """

    resposta = llm.invoke(prompt_final)

    return resposta.content, contexto_final


st.set_page_config(page_title="Chat de RH com RAG", layout="wide")
st.title("🤖 Chat de RH - Políticas Internas")

pergunta = st.text_input("Digite sua pergunta sobre políticas internas de RH:")

if pergunta:
    with st.spinner("Consultando políticas internas..."):
        documentos = carregar_documentos()
        chunks = gerar_chunks(documentos)
        chunks = enriquecer_chunks(chunks)
        vectorstore = criar_vectorstore(chunks)

    resposta, fontes = responder_pergunta(pergunta, vectorstore)

    st.subheader("Resposta")
    st.write(resposta)

    st.subheader("Fontes utilizadas")
    for i, doc in enumerate(fontes, start=1):
        st.markdown(f"**Trecho {i}**")
        st.write(f"Documento: {doc.metadata.get('documento')}")
        st.write(f"Categoria: {doc.metadata.get('categoria')}")
        st.write(doc.page_content)
        st.divider()
