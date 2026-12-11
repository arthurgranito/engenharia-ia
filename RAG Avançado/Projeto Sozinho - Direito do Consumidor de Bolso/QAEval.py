import json
import sys
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from langchain_classic.evaluation.qa import QAEvalChain
from langchain_community.callbacks import get_openai_callback
from langchain_openai import ChatOpenAI

from rag import CONFIG_PADRAO, responder

GABARITO_PATH = Path("gabarito.json")
PASTA_RESULTADOS = Path("resultados")

VARIACOES = {
    "padrao": {},
    "chunk_600": {"chunk_size": 600},
    "chunk_2000": {"chunk_size": 2000},
    "k_4": {"k": 4},
    "k_12": {"k": 12},
    "multi_query": {"estrategia_consulta": "multi_query"},
    "modelo_gpt4o_mini": {"modelo": "gpt-4o-mini"},
}

juiz = ChatOpenAI(model="gpt-4o-mini", temperature=0)
eval_chain = QAEvalChain.from_llm(juiz)


def carregar_gabarito():
    with open(GABARITO_PATH, encoding="utf-8") as f:
        return json.load(f)


def gerar_respostas(gabarito, config):
    perguntas_respostas = []
    geracoes = []
    detalhes = []

    with get_openai_callback() as cb:
        for i, item in enumerate(gabarito, start=1):
            print(f" [{i}/{len(gabarito)}] {item['pergunta'][:60]}")

            inicio = time.perf_counter()
            resultado = responder(item["pergunta"], [], config)
            tempo = time.perf_counter() - inicio

            perguntas_respostas.append({
                "pergunta": item['pergunta'],
                "resposta": item["resposta"],
            })
            geracoes.append({"resultado": resultado["resposta"]})
            detalhes.append({
                "pergunta": item["pergunta"],
                "fonte_esperada": item.get("fonte", ""),
                "resposta_esperada": item["resposta"],
                "resposta_gerada": resultado["resposta"],
                "fontes_usadas": [
                    f"{d.metadata['lei']}, art. {d.metadata['artigo']}"
                    for d in resultado["fontes"]
                ],
                "tempo_s": round(tempo, 2),
            })

    return perguntas_respostas, geracoes, detalhes, cb.total_cost


def ler_veredito(texto):
    texto = texto.upper()
    if "INCORRECT" in texto:
        return "INCORRECT"
    if "CORRECT" in texto:
        return "CORRECT"
    return "DESCONHECIDO"


def avaliar(perguntas_respostas, geracoes):
    """Pede ao juiz um veredito para cada resposta e devolve a lista de vereditos."""
    avaliacoes = eval_chain.evaluate(
        perguntas_respostas,
        geracoes,
        question_key="pergunta",
        answer_key="resposta",
        prediction_key="resultado",
    )
    return [ler_veredito(a["results"]) for a in avaliacoes]


def rodar_variacao(nome, gabarito):
    config = VARIACOES[nome]
    config_completa = {**CONFIG_PADRAO, **config}
    print(f"\n=== {nome} === {config_completa}")

    perguntas_respostas, geracoes, detalhes, custo = gerar_respostas(gabarito, config)
    vereditos = avaliar(
        perguntas_respostas,
        geracoes,
    )  # fora do callback: o custo do juiz não entra

    for detalhe, veredito in zip(detalhes, vereditos):
        detalhe["veredito"] = veredito

    acertos = vereditos.count("CORRECT")
    total = len(vereditos)
    tempo_medio = sum(d["tempo_s"] for d in detalhes) / total

    resultado = {
        "variacao": nome,
        "config": config_completa,
        "data": datetime.now().isoformat(timespec="seconds"),
        "acertos": acertos,
        "total": total,
        "taxa": round(acertos / total, 3),
        "tempo_medio_s": round(tempo_medio, 2),
        "custo_usd": round(custo, 5),
        "itens": detalhes,
    }

    PASTA_RESULTADOS.mkdir(exist_ok=True)
    with open(PASTA_RESULTADOS / f"{nome}.json", "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)

    print(
        f"  -> {acertos}/{total} corretas | {tempo_medio:.1f} s por pergunta | US$ "
        f"{custo:.4f}",
    )

    erradas = [d["pergunta"] for d in detalhes if d["veredito"] != "CORRECT"]
    if erradas:
        print("  Erradas:")
        for p in erradas:
            print(f"    - {p}")

    return resultado


def montar_tabela():
    linhas = [
        "| Variação | Acertos | Tempo médio (s) | Custo (US$) |",
        "| --- | --- | --- | --- |",
    ]
    for arquivo in sorted(PASTA_RESULTADOS.glob("*.json")):
        with open(arquivo, encoding="utf-8") as f:
            r = json.load(f)
        linhas.append(
            f"| {r['variacao']} | {r['acertos']}/{r['total']} | "
            f"{r['tempo_medio_s']} | {r['custo_usd']} |",
        )
    tabela = "\n".join(linhas)
    print("\n" + tabela)
    return tabela

if __name__ == "__main__":
    argumentos = sys.argv[1:]

    if argumentos == ["--tabela"]:
        montar_tabela()
        sys.exit()

    if argumentos == ["--todas"]:
        nomes = list(VARIACOES)
    elif argumentos:
        nomes = argumentos
    else:
        nomes = ["padrao"]

    desconhecidas = [n for n in nomes if n not in VARIACOES]
    if desconhecidas:
        sys.exit(f"Variação desconhecida: {desconhecidas}. Opções: {list(VARIACOES)}")

    gabarito = carregar_gabarito()
    for nome in nomes:
        rodar_variacao(nome, gabarito)

    montar_tabela()
