# 📘 Pergunte ao Manual

Chat que responde perguntas sobre manuais em PDF usando **RAG (Retrieval-Augmented Generation)** com LangChain. As respostas citam o documento e a página de onde a informação veio, e quando a resposta não está nos manuais, o sistema diz que não encontrou em vez de inventar.

Projeto feito ao final do curso *Arquiteturas RAG com LLMs: embeddings, busca semântica e criação de agentes com LangChain* (Alura), sem uso de IA para escrever o código.

## Funcionalidades

- Responde perguntas sobre 4 manuais em PDF
- Mostra as fontes de cada resposta (documento e página)
- Responde "Não encontrei essa informação nos manuais." quando a pergunta está fora dos documentos
- Entende perguntas de continuação, como "e no caso de atraso?", usando o histórico da conversa
- Faz re-ranking dos trechos antes de responder, para mandar ao LLM só os mais relevantes
- Banco vetorial salvo em disco: os PDFs só são processados na primeira execução
- Interface de chat em Streamlit, com resposta em streaming

## Como funciona

```mermaid
flowchart LR
    subgraph Indexação - roda uma vez
        A[PDFs] --> B[PyPDFLoader]
        B --> C[RecursiveCharacterTextSplitter]
        C --> D[OpenAI Embeddings]
        D --> E[(Chroma)]
    end
    subgraph Pergunta - roda a cada mensagem
        F[Pergunta + histórico] --> G[LLM reescreve a pergunta]
        G --> H[Retriever busca 10 trechos]
        E --> H
        H --> I[LLM dá nota de 0 a 10 para cada trecho]
        I --> J[Top 3 trechos]
        J --> K[Prompt + LLM]
        K --> L[Resposta + fontes]
    end
```

1. **Indexação:** os PDFs são carregados com `PyPDFLoader`, divididos em chunks com `RecursiveCharacterTextSplitter`, transformados em vetores com `text-embedding-3-small` e salvos no Chroma. Cada chunk guarda o documento e a página nos metadados.
2. **Reescrita da pergunta:** se já existe conversa, o LLM transforma a pergunta nova numa pergunta completa. Exemplo: "e no caso de atraso?" vira "O que acontece se eu entregar um trabalho da faculdade com atraso?". Sem isso, a busca não saberia do que se trata.
3. **Busca:** o retriever traz os 10 chunks mais parecidos com a pergunta reescrita.
4. **Re-ranking:** o LLM avalia cada um dos 10 chunks com uma nota de 0 a 10, e só os 3 melhores seguem.
5. **Resposta:** os 3 chunks, o histórico e a pergunta preenchem um `PromptTemplate`, que vai para o LLM numa chain (`prompt | llm | StrOutputParser()`). A resposta aparece em streaming.

## Tecnologias

- Python
- LangChain (`langchain-core`, `langchain-community`, `langchain-openai`, `langchain-text-splitters`)
- OpenAI: `gpt-4o-mini` (respostas, reescrita e re-ranking) e `text-embedding-3-small` (embeddings)
- Chroma (banco vetorial principal) e FAISS (usado na primeira versão e no script de diagnóstico)
- Streamlit
- pypdf

## Como rodar

1. Clone o repositório e entre na pasta:

```bash
git clone <url-do-repositorio>
cd Projeto-sozinho-Pergunta-ao-manual
```

2. Crie e ative um ambiente virtual:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate
```

3. Instale as dependências:

```bash
pip install langchain-core langchain-community langchain-openai langchain-text-splitters chromadb faiss-cpu pypdf streamlit python-dotenv
```

4. Crie um arquivo `.env` na raiz com a sua chave da OpenAI:

```
OPENAI_API_KEY=sua-chave-aqui
```

5. Rode o app:

```bash
streamlit run main.py
```

Na primeira execução, o banco `chroma_db/` é criado. Nas próximas, ele só é carregado.

> Se você mudar os PDFs, o tamanho dos chunks ou os metadados, apague a pasta `chroma_db/` para o banco ser recriado.

## Estrutura

```
├── main.py               # app Streamlit com o RAG completo
├── teste_similarity.py   # diagnóstico: mostra os chunks encontrados e o score de cada um
├── docs/                 # os 4 manuais em PDF
├── .streamlit/
│   └── config.toml       # tema escuro
├── .env                  # chave da OpenAI (não vai para o Git)
└── chroma_db/            # banco vetorial gerado (não vai para o Git)
```

## Configuração escolhida

| Parâmetro | Valor |
| --- | --- |
| `chunk_size` | 1000 |
| `chunk_overlap` | 200 |
| Modelo de embeddings | `text-embedding-3-small` |
| LLM | `gpt-4o-mini`, temperatura 0 |
| Trechos buscados | 10 |
| Trechos enviados ao LLM depois do re-ranking | 3 |
| Mensagens do histórico no prompt | últimas 6 |

## Os documentos

Os 4 manuais são **fictícios**, criados para estudo. Empresas, produtos e valores são inventados:

- Regulamento Acadêmico da Faculdade Horizonte de Tecnologia
- Manual do Usuário do Smartphone Nébula X5
- Regulamento Interno da Academia Pulso Fit
- Manual do Proprietário do Patinete Elétrico Trilha 350

Alguns assuntos aparecem em mais de um documento de propósito (atraso, garantia de bateria, carregamento, resistência à água), para testar se o sistema busca no documento certo.

## Testes

O sistema foi testado com um gabarito de 21 perguntas com resposta, documento e página conhecidos:

- 15 perguntas diretas
- 4 perguntas com o mesmo tema em documentos diferentes
- 2 perguntas em sequência para testar o histórico
- 2 perguntas fora dos documentos, que devem ser respondidas com "não encontrei"

**Resultado: 21 de 21 acertos com a fonte correta.**

## Experimento: o caso do "50 psi"

Na primeira versão, a pergunta *"Qual a calibragem certa dos pneus do patinete?"* era respondida com "não encontrei", mesmo com a informação na página 3 do manual do patinete.

Com o `teste_similarity.py` (busca com `similarity_search_with_score` e k=8), o chunk certo apareceu só na **7ª posição**. Como o app usava k=4, ele nunca chegava ao LLM. Três motivos:

- Com `chunk_size=600`, a página 3 foi cortada em duas, e a frase do "50 psi" caiu num chunk curto, cheio de texto sobre água e freios.
- O chunk de especificações tem a palavra "Pneus" ("Pneus: 10 polegadas") e ficou em 1º lugar, mesmo sendo a informação errada.
- A pergunta usa "calibragem", e o manual usa "calibrados" e "pressão".

| Configuração | Posição do chunk certo |
| --- | --- |
| `chunk_size=600`, pergunta original | 7ª (fora do top 4) |
| `chunk_size=600`, pergunta "pressão dos pneus" | _preencher_ |
| `chunk_size=1000` | _preencher_ |
| `chunk_size=300` | _preencher_ |
| `chunk_size=1000` + re-ranking (versão final) | entre os 3 enviados ao LLM |

A versão final resolve o caso com chunks maiores (a página inteira cabe num chunk) e com o re-ranking, que reordena os 10 trechos pela relevância real.

## Decisões e trade-offs

- **Re-ranking com o próprio LLM:** em vez de um modelo de re-ranking dedicado, o `gpt-4o-mini` dá uma nota para cada trecho. Melhora muito a qualidade, mas custa **10 chamadas extras ao LLM por pergunta**, o que aumenta o tempo de resposta e o custo.
- **Reescrita da pergunta:** mais 1 chamada ao LLM por pergunta (a partir da segunda mensagem), mas é o que faz a busca funcionar numa conversa.
- **FAISS → Chroma:** a primeira versão usava FAISS com `save_local`/`load_local`. O Chroma foi adotado na versão final por persistir em disco direto pelo `persist_directory`.

## Limitações e próximos passos

- A lista de PDFs está fixa no código; poderia ler todos os arquivos da pasta `docs/`.
- Se os PDFs mudam, o banco não se atualiza sozinho: é preciso apagar `chroma_db/`.
- O re-ranking poderia usar um modelo dedicado (cross-encoder) para ser mais rápido e barato.
- Medir a qualidade de forma automática com um conjunto de avaliação (próximo projeto da carreira).

## O que aprendi

_Escreva aqui, com suas palavras, em umas 5 linhas: o que é chunking e por que existe overlap, o que são embeddings, o que o retriever faz e por que o re-ranking e a reescrita da pergunta foram necessários._