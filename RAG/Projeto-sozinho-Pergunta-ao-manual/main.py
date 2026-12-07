import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
import streamlit as st

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# PERSIST_DIRECTORY = "./faiis_db"
PERSIST_DIRECTORY = "./chroma_db"

EMBEDDING_MODEL = "text-embedding-3-small"

embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL, openai_api_key=OPENAI_API_KEY)
LLM_MODEL = "gpt-4o-mini"


@st.cache_data
def load_documents():

    caminhos = [
        "docs/Manual_Patinete_Eletrico_Trilha_350.pdf",
        "docs/Manual_Smartphone_Nebula_X5.pdf",
        "docs/Regulamento_Academia_Pulso_Fit.pdf",
        "docs/Regulamento_Academico_Faculdade_Horizonte.pdf",
    ]

    docs = []

    for caminho in caminhos:
        loader = PyPDFLoader(caminho)

        docs_carregados = loader.load()

        for doc in docs_carregados:
            doc.metadata["documento"] = caminho

        docs.extend(docs_carregados)
    return docs


def gerar_chunks(docs):
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)

    return text_splitter.split_documents(docs)


@st.cache_resource
def create_vectorstore(_chunks):

    if Path(PERSIST_DIRECTORY).exists():
        vectorstore = Chroma(
            embedding_function=embeddings, persist_directory=PERSIST_DIRECTORY
        )
        # faiss = FAISS.load_local(
        #     PERSIST_DIRECTORY,
        #     embeddings,
        #     allow_dangerous_deserialization=True
        # )
    else:
        vectorstore = Chroma.from_documents(
            documents=_chunks, embedding=embeddings, persist_directory=PERSIST_DIRECTORY
        )
        # faiss = FAISS.from_documents(_chunks, embeddings)

        # faiss.save_local(PERSIST_DIRECTORY)

    # return faiss
    return vectorstore


def rerank_docs(pergunta, documents, llm):
    prompt_rerank = PromptTemplate(
        input_variables=["pergunta", "contexto"],
        template="""
        Você é um especialista em manuais de instruções.

        Pergunta do usuário:
        {pergunta}

        Trecho do documento:
        {contexto}

        Avalie a relevância desse trecho para responder a pergunta.
        Responda apenas com um número de 0 a 10.
        """,
    )

    documentos_com_score = []

    for doc in documents:
        resposta_score = llm.invoke(
            prompt_rerank.format(pergunta=pergunta, contexto=doc.page_content)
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


def formatar_historico(historico):
    return "\n".join(f"{m['role']}: {m['content']}" for m in historico[-6:])


def reescrever_pergunta(pergunta, historico, llm):
    if not historico:
        return pergunta

    prompt = PromptTemplate.from_template("""
    Dado o histórico da conversa e a nova pergunta do usuário,
    reescreva a nova pergunta para que ela faça sentido sozinha, sem precisar do histórico.
    NÃO responda a pergunta. Apenas reescreva.
    
    Histórico:
    {historico}
    
    Nova pergunta: {pergunta}
    
    Pergunta reescrita:""")

    chain = prompt | llm
    return chain.invoke(
        {
            "historico": formatar_historico(historico),
            "pergunta": pergunta,
        }
    ).content


def responder_pergunta(pergunta, vectorstore, historico):
    llm = ChatOpenAI(model=LLM_MODEL, temperature=0)

    pergunta_reescrita = reescrever_pergunta(pergunta, historico, llm)

    retriever = vectorstore.as_retriever(search_kwargs={"k": 10})

    docs_recuperados = retriever.invoke(pergunta_reescrita)

    docs_rerankeados = rerank_docs(pergunta_reescrita, docs_recuperados, llm)

    contexto_final = docs_rerankeados[:3]

    contexto_texto = "\n\n".join([doc.page_content for doc in contexto_final])

    prompt = PromptTemplate.from_template("""
    Você é um agente que responde dúvidas sobre manuais de instruções.
    Responda APENAS com base no contexto abaixo.
    Se a pergunta não estiver no contexto, diga: "Não encontrei essa informação nos manuais."

    Histórico da conversa:
    {historico}
    
    Contexto:
    {contexto}
    
    Pergunta:
    {pergunta}
    """)

    chain = prompt | llm | StrOutputParser()

    resposta_stream = chain.stream(
        {
            "historico": formatar_historico(historico),
            "contexto": contexto_texto,
            "pergunta": pergunta_reescrita,
        }
    )

    return resposta_stream, contexto_final, pergunta_reescrita


st.set_page_config(page_title="Pergunte ao Manual", page_icon="📘", layout="centered")

st.markdown(
    """
<style>
#MainMenu, footer {visibility: hidden;}
.block-container {padding-top: 2rem; padding-bottom: 6rem;}
.fonte {
    display: inline-block; padding: 2px 10px; margin: 2px 4px 2px 0;
    border-radius: 12px; background: #2f2f2f; font-size: 0.8rem; color: #b4b4b4;
}
</style>
""",
    unsafe_allow_html=True,
)

if "historico" not in st.session_state:
    st.session_state.historico = []


def nome_bonito(caminho):
    return Path(caminho).stem.replace("_", " ")


def mostrar_fontes(fontes):
    pilulas = "".join(
        f'<span class="fonte">📄 {f["documento"]} · p. {f["pagina"]}</span>'
        for f in fontes
    )
    st.markdown(pilulas, unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 📘 Pergunte ao Manual")
    st.caption("RAG com LangChain, Chroma e re-ranking")
    if st.button("➕ Nova conversa", use_container_width=True):
        st.session_state.historico = []
        st.rerun()
    st.divider()
    st.markdown("**Manuais carregados**")
    for c in [
        "Manual_Patinete_Eletrico_Trilha_350",
        "Manual_Smartphone_Nebula_X5",
        "Regulamento_Academia_Pulso_Fit",
        "Regulamento_Academico_Faculdade_Horizonte",
    ]:
        st.caption(f"📄 {c.replace('_', ' ')}")

sugestao = None
if not st.session_state.historico:
    st.markdown(
        "<h2 style='text-align:center; margin-top:3rem;'>Como posso ajudar?</h2>",
        unsafe_allow_html=True,
    )
    col1, col2 = st.columns(2)
    exemplos = [
        "Qual a autonomia do patinete?",
        "O celular travou, o que eu faço?",
        "Quanto custa o plano anual da academia?",
        "Como funciona a entrega de trabalhos na faculdade?",
    ]
    for i, texto in enumerate(exemplos):
        with col1 if i % 2 == 0 else col2:
            if st.button(texto, use_container_width=True):
                sugestao = texto

for msg in st.session_state.historico:
    avatar = "🧑" if msg["role"] == "user" else "📘"
    with st.chat_message(msg["role"], avatar=avatar):
        st.write(msg["content"])
        if msg.get("fontes"):
            mostrar_fontes(msg["fontes"])

pergunta = st.chat_input("Pergunte sobre os manuais...") or sugestao

if pergunta:
    with st.chat_message("user", avatar="🧑"):
        st.write(pergunta)

    documentos = load_documents()
    chunks = gerar_chunks(documentos)
    vectorstore = create_vectorstore(chunks)

    with st.chat_message("assistant", avatar="📘"):
        with st.spinner("Procurando nos manuais..."):
            resposta_stream, fontes, pergunta_reescrita = responder_pergunta(
                pergunta, vectorstore, st.session_state.historico
            )

        resposta_texto = st.write_stream(resposta_stream)

        fontes_info = [
            {
                "documento": nome_bonito(d.metadata.get("documento")),
                "pagina": d.metadata.get("page") + 1,
            }
            for d in fontes
        ]
        mostrar_fontes(fontes_info)
        st.caption(f"🔎 Busquei por: {pergunta_reescrita}")

    st.session_state.historico.append({"role": "user", "content": pergunta})
    st.session_state.historico.append(
        {"role": "assistant", "content": resposta_texto, "fontes": fontes_info}
    )
