from uuid import uuid4

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from rag import responder

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

historicos: dict[str, list[dict]] = {}

class PerguntaIn(BaseModel):
    pergunta: str
    sessao_id: str | None = None


@app.post("/perguntar")
def perguntar(dados: PerguntaIn):
    sessao_id = dados.sessao_id or str(uuid4())
    historico = historicos.setdefault(sessao_id, [])

    resultado = responder(dados.pergunta, historico, None)

    historico.append({"role": "user", "content": dados.pergunta})
    historico.append({"role": "assistant", "content": resultado["resposta"]})

    return {
        "sessao_id": sessao_id,
        "resposta": resultado["resposta"],
        "pergunta_usada": resultado["pergunta_usada"],
        "fontes": [
            {"lei": d.metadata["lei"], "artigo": d.metadata["artigo"]}
            for d in resultado["fontes"]
        ],
    }
