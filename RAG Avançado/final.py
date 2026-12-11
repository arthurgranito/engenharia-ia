import json
import random

from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from transformers import AutoTokenizer
from langchain_text_splitters import CharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings
# from langchain_ollama.llms import OllamaLLM
from langchain_core.output_parsers import (
    StrOutputParser,
    CommaSeparatedListOutputParser,
)
from pathlib import Path
from langchain_openai import ChatOpenAI
from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv
from langchain_core.runnables import RunnablePassthrough
from langchain_classic.retrievers.multi_query import MultiQueryRetriever
from langchain_classic.evaluation.qa import QAEvalChain, QAGenerateChain

import os

load_dotenv()

# pdfs = DirectoryLoader("docs", glob="*.pdf").load()

VECTORSTORE_PATH = "vectorstore/faiss_index"

# embeddings = OllamaEmbeddings(model="bge-m3:567m")

embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small",
    api_key=os.getenv("OPENAI_API_KEY"),
)

# Carregar PDFs
pdfs = []

caminhos = [
    "docs/GTB_gold_Nov23.pdf",
    "docs/GTB_platinum_Nov23.pdf",
    "docs/GTB_standard_Nov23.pdf",
]

for caminho in caminhos:
    documentos = PyPDFLoader(caminho).load()
    pdfs.extend(documentos)

# Dividir documentos
splitter = CharacterTextSplitter(
    chunk_size=1250,
    chunk_overlap=150,
    separator="\n",
)

pedacos = splitter.split_documents(pdfs)

# Carregar ou criar FAISS
if Path(VECTORSTORE_PATH).exists():

    print("Carregando FAISS existente...")

    vectorstore = FAISS.load_local(
        VECTORSTORE_PATH,
        embeddings,
        allow_dangerous_deserialization=True,
    )

else:

    print("Criando banco vetorial pela primeira vez...")

    vectorstore = FAISS.from_documents(
        documents=pedacos,
        embedding=embeddings,
    )

    vectorstore.save_local(VECTORSTORE_PATH)

modelo = ChatOpenAI(
    model="gpt-4o-mini",
    api_key=os.getenv("OPENAI_API_KEY"),
)

rewriter_prompt_template = """
Gere uma consulta de pesquisa para o banco de dados de vetores (Vector DB) a partir 
de uma pergunta do usuário,
permitindo uma resposta mais precisa por meio da busca semântica.
Basta retornar a consulta revisada do Vector DB, entre aspas.

Pergunta do usuário: {user_question}
Consulta revisada do Vector DB:
"""

rewriter_prompt = PromptTemplate.from_template(rewriter_prompt_template)

rewriter_chain = rewriter_prompt | modelo | StrOutputParser()

retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "Responda usando exclusivamente os conteúdos fornecidos. Seja breve na "
        "resposta. \n\nContexto:\n{contexto}",
    ),
    ("human", "{query}"),
])

cadeia = prompt | modelo | StrOutputParser()

pergunta = "como fazer um seguro viagem?"

trechos = retriever.invoke(pergunta)

contexto = "\n\n".join(trecho.page_content for trecho in trechos)

# cadeia.invoke({"query": pergunta, "contexto": contexto})

rag_chain = (
    {
        "contexto": RunnablePassthrough() | retriever,
        "query": RunnablePassthrough(),
    }
    | prompt
    | modelo
    | StrOutputParser()
)

# print(rag_chain.invoke(pergunta))

rewriter_rag_chain = (
    {
        "contexto": RunnablePassthrough() | rewriter_chain | retriever,
        "query": RunnablePassthrough(),
    }
    | prompt
    | modelo
    | StrOutputParser()
)

# print(rewriter_rag_chain.invoke(pergunta))

multi_query_prompt_template = """Você é um assistente de modelo de linguagem de IA. 
Sua tarefa é gerar versões diferentes da pergunta do usuário para recuperar 
documentos relevantes de um banco de dados vetorial.
Ao gerar múltiplas perspectivas sobre a pergunta do usuário, seu objetivo é ajudar o 
usuário a superar algumas das limitações da busca por similaridade baseada em distância.
Forneça essas perguntas alternativas separadas por quebras de linha.
Pergunta original: {question}"""

# multi_query_prompt = PromptTemplate.from_template(multi_query_prompt_template)
#
# multi_query_chain = multi_query_prompt | modelo | CommaSeparatedListOutputParser()
#
# multi_retriever = MultiQueryRetriever(retriever=retriever,
# llm_chain=multi_query_chain)

# multi_query_rag_chain = (
#     {"contexto": RunnablePassthrough() | multi_retriever,
#     "query": RunnablePassthrough()}
#     | prompt
#     | modelo
#     | StrOutputParser()
# )

# print(multi_query_rag_chain.invoke(pergunta))

eval_chain = QAEvalChain.from_llm(modelo)


def avaliar(perguntas_respostas, geracoes):
    # perguntas_respostas: query, answer
    # geracoes: result
    avaliacoes = eval_chain.evaluate(perguntas_respostas, geracoes)
    corretas = 0
    for i, _ in enumerate(perguntas_respostas):
        resultado = avaliacoes[i]["results"].split("\n")[-1].split(":")[-1].strip()
        if resultado == "CORRECT":
            corretas += 1
    return corretas / len(perguntas_respostas)


# COMENTADO POIS RODEI UMA VEZ E SALVEI O JSON PARA NAO TER QUE GASTAR CRÉDITO TODA HORA
# pedacos_avaliacao = random.sample(
#     pedacos,
#     k=min(5, len(pedacos))
# )
#
# qa_chain = QAGenerateChain.from_llm(modelo)
#
# perguntas_respostas = qa_chain.batch(
#     [{"doc": p.page_content} for p in pedacos_avaliacao],
# )
#
# with open("dataset_avaliacao.json", "w", encoding="utf-8") as arq:
#     json.dump(
#         perguntas_respostas,
#         arq,
#         ensure_ascii=False,
#         indent=4
#     )
#
# print(f"perguntas geradas: {len(perguntas_respostas)}")
# print("Dataset salvo com sucesso!")

with open("dataset_avaliacao.json", "r", encoding="utf-8") as file:
    pairs = json.load(file)
    perguntas_respostas = [item["qa_pairs"] if "qa_pairs" in item else item for item in pairs]

geracoes_rag = []
for pr in perguntas_respostas:
    geracoes_rag.append({"result": rag_chain.invoke(pr["query"])})

print(avaliar(perguntas_respostas, geracoes_rag))