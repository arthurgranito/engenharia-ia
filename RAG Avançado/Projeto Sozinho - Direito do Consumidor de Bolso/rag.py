import json

from dotenv import load_dotenv
import os

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain_openai import ChatOpenAI
from langsmith import traceable

from indexacao import criar_vectorstore

load_dotenv()

CONFIG_PADRAO = {
    "chunk_size": 1250,
    "k": 8,
    "modelo": "gpt-6-luna",
    "estrategia_consulta": "simples",
}


def rerank_docs(pergunta, trechos, top_n):

    prompt_rerank = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            Você é um avaliador de relevância de trechos da lei.
            Sua tarefa é escolher quais trechos ajudam a responder a pergunta do 
            usuário.

            Critérios:
            - Um trecho é relevante se contém a regra, o prazo ou a condição que 
            responde a pergunta.
            - Um trecho que só menciona o assunto, sem responder, é pouco relevante.
            - Ignore se o trecho é longo ou curto: avalie só o conteúdo.

            Formato da resposta:
            - Responda APENAS com uma lista JSON com os números dos trechos mais 
            relevantes,
              do mais relevante para o menos relevante, com no máximo {top_n} números.
            - Exemplo de resposta válida: [4, 1, 7]
            - Se nenhum trecho for relevante, responda: []
            - Não escreva nenhuma explicação, só a lista.
            """,
        ),
        (
            "human",
            """
            Pergunta: {pergunta}

            Trechos:
            {trechos}
            """,
        ),
    ])

    trechos_numerados = "\n\n".join(
        f"[{i}] ({t.metadata['lei']}, art. {t.metadata['artigo']})\n{t.page_content}"
            for i, t in enumerate(trechos, start=1)
    )

    model_rerank = ChatOpenAI(model="gpt-6-luna", api_key=os.getenv("OPENAI_API_KEY"))

    chain_rerank = prompt_rerank | model_rerank | StrOutputParser()

    resposta_rerank = chain_rerank.invoke({
        "pergunta": pergunta,
        "trechos": trechos_numerados,
        "top_n": top_n,
    })

    try:
        numeros = json.loads(resposta_rerank)
        melhores = [trechos[n - 1] for n in numeros]
    except (json.JSONDecodeError, IndexError, TypeError):
        melhores = trechos[:top_n]

    contexto = "\n\n".join(
        f"[{t.metadata['lei']}, art. {t.metadata['artigo']}]\n{t.page_content}"
            for t in melhores
    )

    return contexto, melhores


def formatar_historico(historico):
    return "\n".join(f"{m['role']}: {m['content']}" for m in historico[-6:])


def reescrever_pergunta(pergunta, historico, llm):
    if not historico:
        return pergunta

    prompt = PromptTemplate.from_template(
        """
            Dado o histórico da conversa e a nova pergunta do usuário,
            reescreva a nova pergunta para que ela faça sentido sozinha, sem precisar 
            do histórico.
            NÃO responda a pergunta. Apenas reescreva.
            
            Histórico:
            {historico}
            
            Nova pergunta: {pergunta}
            
            Pergunta reescrita:""",
    )

    chain = prompt | llm | StrOutputParser()
    return chain.invoke({
        "historico": historico,
        "pergunta": pergunta,
    }).strip()


# config = {chunk_size, k, modelo, estrategia_consulta}
@traceable
def responder(pergunta, historico, config):
    cfg = {**CONFIG_PADRAO, **(config or {})}

    chunk_size = cfg["chunk_size"]
    k = cfg["k"]
    modelo = cfg["modelo"]
    estrategia_consulta = cfg["estrategia_consulta"]

    model = ChatOpenAI(
        model=modelo,
        api_key=os.getenv("OPENAI_API_KEY"),
    )

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            Você é um assistente que explica direitos do consumidor brasileiro em 
            linguagem simples.
            Você responde SOMENTE com base nos trechos de lei fornecidos no contexto 
            abaixo.

            Regras:
            1. Use apenas as informações do contexto. Não use conhecimento próprio 
            sobre 
            leis.
            2. Toda afirmação deve citar a fonte entre parênteses, no formato (CDC, 
            art. 49) ou (Decreto 13.135/2026, art. 5º).
            3. Se o contexto responder só parte da pergunta, responda essa parte 
            citando a fonte
            e diga claramente o que não está nos trechos. Só use a frase "Não encontrei essa
            informação no CDC nem no Decreto do SAC." quando o contexto não tiver nada que ajude.
            Não complete a resposta com conselhos ou informações que não estejam nos trechos.
            4. Explique como se estivesse falando com alguém que nunca leu uma lei: 
            frases curtas, sem juridiquês. Se precisar usar um termo técnico, 
            explique o 
            que ele significa.
            5. Se a lei tiver prazo, valor ou condição (por exemplo "7 dias a contar da 
            assinatura ou do recebimento"), escreva a condição inteira. Não resuma 
            prazos.
            6. Use o histórico só para entender a pergunta. A resposta continua vindo 
            do 
            contexto.
            7. Termine sempre com a frase: "Isto é uma orientação geral, 
            não substitui um 
            advogado ou o Procon."

            Histórico da conversa:
            {historico}

            Contexto (trechos da lei):
            {contexto}
            """,
        ),
        ("human", "{pergunta}"),
    ])

    vectorstore = criar_vectorstore(chunk_size)

    retriever = vectorstore.as_retriever(search_kwargs={"k": k})

    historico_texto = formatar_historico(historico)
    pergunta_reescrita = reescrever_pergunta(pergunta, historico_texto, model)

    trechos = retriever.invoke(pergunta_reescrita)

    contexto, melhores = rerank_docs(pergunta_reescrita, trechos, 3)

    rag_chain = prompt | model | StrOutputParser()

    resposta = rag_chain.invoke({
        "historico": historico_texto,
        "contexto": contexto,
        "pergunta": pergunta_reescrita,
    })

    return {
        "resposta": resposta,
        "fontes": melhores,
        "pergunta_usada": pergunta_reescrita,
    }
