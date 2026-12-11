import os

import math
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
import re

from langchain_text_splitters import RecursiveCharacterTextSplitter


def separar_por_artigo(caminho, lei):
    paginas = PyPDFLoader(caminho).load()

    # 1. junta todas as páginas num texto só
    texto = "\n".join(pagina.page_content for pagina in paginas)

    # 2. corta o texto antes de cada linha que começa com "Art. <numero>"
    blocos = re.split(r"\n\s*(?=Art\.\s*\d)", texto)

    documentos = []

    for bloco in blocos:
        bloco = bloco.strip()  # tira espaços do começo antes de procurar o número
        # 3. lê o número do artigo no começo do bloco
        achou = re.match(r"Art\.\s*(\d+(?:-[A-Z])?)", bloco)
        artigo = achou.group(1) if achou else "preâmbulo"

        documentos.append(
            Document(
                page_content=bloco.strip(),
                metadata={"lei": lei, "artigo": artigo},
            ),
        )
    return documentos


def criar_vectorstore(chunk_size):
    vectorstore_path = f"vectorstore/chroma_{chunk_size}"

    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small",
        api_key=os.getenv("OPENAI_API_KEY"),
    )

    caminhos = {
        "docs/CDC_Lei_8078_1990.pdf": "CDC",
        "docs/Decreto_SAC_13135_2026.pdf": "Decreto 13.135/2026",
    }

    if Path(vectorstore_path).exists():
        vectorstore = Chroma(
            embedding_function=embeddings,
            persist_directory=vectorstore_path,
        )
    else:
        artigos = []
        for caminho, lei in caminhos.items():
            artigos.extend(separar_por_artigo(caminho, lei))

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=math.ceil(chunk_size * 0.10),
        )
        pedacos = splitter.split_documents(artigos)

        vectorstore = Chroma.from_documents(
            documents=pedacos,
            embedding=embeddings,
            persist_directory=vectorstore_path,
        )

    return vectorstore
