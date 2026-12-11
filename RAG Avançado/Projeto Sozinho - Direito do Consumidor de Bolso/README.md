# ⚖️ Direito do Consumidor de Bolso

Chat que tira dúvidas sobre direitos do consumidor com base no **Código de Defesa do Consumidor (Lei 8.078/1990)** e no
**Decreto do SAC (Decreto 13.135/2026)**. Cada resposta cita o artigo da lei de onde a informação veio. Quando a lei não
responde, o sistema diz que não encontrou, em vez de inventar.

Projeto feito ao final do curso *LangChain: Técnicas Avançadas de RAG* (Alura). O backend RAG foi escrito sem uso de IA;
o frontend foi gerado com auxílio do Cursor.

> Orientação geral baseada no texto da lei. Não substitui um advogado ou o Procon.

## Funcionalidades

- Respostas em linguagem simples, citando lei e artigo, por exemplo: (CDC, art. 49)
- Resposta parcial quando a lei cobre só parte da pergunta, dizendo o que não está nos trechos
- "Não encontrei essa informação no CDC nem no Decreto do SAC." para perguntas fora dos documentos
- Conversa com histórico: perguntas como "e se a loja não devolver o dinheiro?" são reescritas com o contexto da
  conversa antes da busca
- Re-ranking dos trechos encontrados antes de responder
- API em FastAPI e frontend próprio em React
- Avaliação automática com gabarito de 21 perguntas e comparação de configurações

## Como funciona

```mermaid
flowchart LR
    subgraph Indexação - roda uma vez por configuração
        A[PDFs da lei] --> B[Divisão por artigo<br/>regex]
        B --> C[RecursiveCharacterTextSplitter<br/>para artigos longos]
        C --> D[Embeddings<br/>text-embedding-3-small]
        D --> E[(Chroma)]
    end
    subgraph Pergunta - roda a cada mensagem
        F[Pergunta + histórico da sessão] --> G[LLM reescreve a pergunta]
        G --> H[Retriever busca 8 trechos]
        E --> H
        H --> I[Re-ranking numa chamada:<br/>LLM devolve os 3 melhores]
        I --> J[Prompt com as regras + LLM]
        J --> K[Resposta + fontes]
    end
```

1. **Indexação por artigo.** Em vez de cortar o texto só por tamanho, o PDF é dividido antes de cada linha que começa
   com "Art. <número>". Cada artigo vira um documento com os metadados `lei` e `artigo`. Artigos muito longos são
   cortados de novo pelo `RecursiveCharacterTextSplitter`, e os pedaços herdam o metadado, então até um parágrafo único
   sabe de qual artigo veio.
2. **Reescrita da pergunta.** Se a sessão já tem histórico, o LLM transforma a pergunta nova numa pergunta completa, que
   faz sentido sozinha.
3. **Busca.** O retriever do Chroma traz os 8 trechos mais parecidos.
4. **Re-ranking numa chamada só.** Os 8 trechos são numerados e enviados juntos ao LLM, que devolve uma lista JSON com
   os números dos 3 mais relevantes (ou `[]` se nenhum servir). Se a resposta vier fora do formato, o plano B é usar os
   3 primeiros da busca.
5. **Resposta.** Os trechos escolhidos entram no prompt com uma etiqueta, por exemplo `[CDC, art. 49]`, para o modelo
   conseguir citar a fonte.

## Tecnologias

- Python, FastAPI e Pydantic
- LangChain (`langchain-core`, `langchain-openai`, `langchain-chroma`, `langchain-text-splitters`,`langchain-community`,
  `langchain-classic`)
- Chroma como banco vetorial
- OpenAI: `gpt-6-luna` (resposta, reescrita e re-ranking) e `text-embedding-3-small` (embeddings)
- LangSmith para rastrear cada pergunta
- `QAEvalChain` para a avaliação, com o `gpt-4o-mini` como juiz
- Frontend: Vite, React, TypeScript, Tailwind e Framer Motion

## Estrutura

```
├── indexacao.py       # divisão por artigo e criação/carga do Chroma
├── rag.py             # reescrita, busca, re-ranking e resposta (função responder)
├── main.py            # API FastAPI com histórico por sessão
├── QAEval.py          # avaliação com o gabarito e comparação de configurações
├── gabarito.json      # 21 perguntas com resposta esperada e artigo
├── resultados/        # resultado de cada configuração avaliada
├── docs/              # PDFs da lei
├── frontend/          # interface do chat
├── .env               # chaves (não vai para o Git)
└── vectorstore/       # índices do Chroma, um por tamanho de chunk (não vai para o Git)
```

## Como rodar

1. Crie e ative o ambiente virtual e instale as dependências:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

pip install -r requirements.txt
```

2. Crie o `.env` na raiz:

```
OPENAI_API_KEY=sua-chave
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=sua-chave-do-langsmith
LANGSMITH_PROJECT=direito-consumidor
```

3. Coloque os PDFs na pasta `docs/`, salvos do site oficial do Planalto (`Ctrl+P` → Salvar como PDF):
    - [CDC, versão atualizada](https://www.planalto.gov.br/ccivil_03/leis/l8078compilado.htm) →
      `docs/CDC_Lei_8078_1990.pdf`
    - [Decreto 13.135/2026](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2026/decreto/D13135.htm) →
      `docs/Decreto_SAC_13135_2026.pdf`

4. Suba a API:

```bash
uvicorn main:app --reload
```

5. Suba o frontend (em outro terminal):

```bash
cd frontend
npm install
npm run dev
```

Na primeira pergunta, o índice do Chroma é criado em `vectorstore/`. Se você mudar os PDFs, a divisão do texto ou os
metadados, apague essa pasta para o índice ser recriado.

## API

`POST /perguntar`

```json
{
  "pergunta": "Posso devolver um produto comprado pela internet?",
  "sessao_id": null
}
```

Resposta:

```json
{
  "sessao_id": "4a93b782-...",
  "resposta": "Sim. Você pode desistir da compra em 7 dias...",
  "pergunta_usada": "Posso devolver um produto comprado pela internet?",
  "fontes": [{ "lei": "CDC", "artigo": "49" }]
}
```

Na primeira pergunta, envie `sessao_id: null` e guarde o id devolvido. Nas seguintes, envie o mesmo id para o histórico
funcionar. `pergunta_usada` mostra a pergunta reescrita que foi usada na busca.

## Avaliação

O gabarito tem 21 perguntas, com respostas conferidas no texto oficial da lei:

| Tipo                                                 | Quantidade |
|------------------------------------------------------|------------|
| Diretas (resposta na cabeça do artigo)               | 12         |
| Resposta num parágrafo ou inciso                     | 4          |
| Decreto do SAC                                       | 2          |
| Fora dos documentos (deve responder "não encontrei") | 2          |
| Caso difícil (resposta parcial)                      | 1          |

Cada configuração responde as 21 perguntas sem histórico, e o `QAEvalChain` (com `gpt-4o-mini` e temperatura 0 como
juiz) marca cada resposta como correta ou incorreta. Para rodar:

```bash
python QAEval.py                 # configuração padrão
python QAEval.py chunk_600 k_4   # variações escolhidas
python QAEval.py --tabela        # tabela com os resultados salvos
```

### Resultados

Configuração padrão: `chunk_size=1250`, `k=8`, modelo `gpt-6-luna`. Cada linha muda uma coisa em relação ao padrão.

| Variação                         | Acertos | Tempo médio por pergunta (s) |
|----------------------------------|---------|------------------------------|
| padrão                           | 20/21   | 3,92                         |
| chunk_size = 600                 | 21/21   | 3,90                         |
| chunk_size = 2000                | 20/21   | 3,76                         |
| k = 4                            | 20/21   | 3,43                         |
| k = 12                           | 21/21   | 3,41                         |
| modelo `gpt-4o-mini` na resposta | 21/21   | 3,10                         |

### O que os números mostram

- **Todas as configurações ficaram entre 20 e 21 acertos.** A diferença de uma pergunta está dentro da variação do
  próprio modelo: o `gpt-6-luna` só aceita temperatura 1, então a mesma pergunta pode sair diferente a cada rodada. A
  pergunta sobre a devolução do dinheiro no arrependimento, por exemplo, errou em duas configurações e acertou nas
  outras.
- **A divisão por artigo foi a decisão que mais pesou.** Como cada trecho carrega o artigo no metadado, a busca
  encontrou o artigo certo em todas as perguntas, e o tamanho do chunk e o `k` quase não mudaram o resultado.
- **O re-ranking funcionou também como filtro.** Nas duas perguntas fora dos documentos, ele devolveu `[]`, o contexto
  chegou vazio e o modelo respondeu "não encontrei".
- **O `gpt-4o-mini` foi o mais rápido**, mas foi descartado porque a OpenAI marcou o desligamento dele para 14/01/2027.
- **O gabarito ficou fácil demais para separar as configurações** (efeito teto). As perguntas usam o vocabulário da
  própria lei.

## Decisões e aprendizados do caminho

- **Divisão por artigo com regex.** A primeira versão encontrava só 41 artigos. O motivo: no PDF do CDC, as linhas dos
  artigos começam com espaços depois da quebra de linha, e a regex exigia o "Art." colado no `\n`. Aceitar espaços
  (`\n\s*(?=Art\.\s*\d)`) levou a 157 blocos.
- **Equilíbrio no prompt.** Com a regra "se não estiver no contexto, diga que não encontrou" muito rígida, o modelo
  recusava perguntas que a lei respondia em parte. Ao liberar a resposta parcial, ele passou a completar com conselhos
  que não estavam na lei. A versão final pede para responder a parte que está nos trechos e dizer claramente o que não
  está.
- **Re-ranking numa chamada.** A primeira ideia era dar uma nota para cada trecho, com 8 chamadas ao LLM por pergunta. A
  versão final manda os 8 trechos numerados numa chamada só e recebe a lista dos melhores.
- **Modelos de API têm prazo de validade.** O `gpt-5-nano`, escolhido no início para o re-ranking, foi desligado pela
  OpenAI em 11/12/2026, no meio do projeto. Ele foi trocado pelo `gpt-6-luna`, o substituto indicado. Por isso, os nomes
  dos modelos ficam numa configuração, não espalhados pelo código.
- **Multi-query não foi testado.** A técnica ajuda quando o usuário pergunta com palavras diferentes das do documento.
  Como o gabarito usa o vocabulário da lei e a busca já acerta o artigo em todas as perguntas, ela não faria diferença
  aqui. Faria sentido com perguntas em linguagem leiga, como "comprei um celular, veio com a tela trincada e a loja só
  quer consertar, posso pedir outro?".

## Limitações

- **Texto revogado.** A versão atualizada do CDC no site do Planalto mostra trechos revogados riscados. No PDF o risco
  some, e esse texto entra no índice como texto normal.
- **Cabeçalho e rodapé do PDF.** A impressão do Chrome coloca data, hora e o endereço da página no topo e no rodapé de
  cada folha, e essas linhas aparecem dentro dos trechos. Dá para evitar desmarcando "Cabeçalhos e rodapés" na impressão
  ou removendo essas linhas com regex.
- **Histórico em memória.** As conversas ficam num dicionário da API e somem quando ela reinicia.
- **Custo não medido.** O `get_openai_callback` não conhece o preço do `gpt-6-luna` e mostra custo zero. O consumo real
  está no LangSmith e no painel da OpenAI.
- **Juiz com prazo.** O juiz da avaliação usa o `gpt-4o-mini`, que tem desligamento previsto para 14/01/2027.

## Próximos passos

- Gabarito com perguntas em linguagem leiga, para testar de verdade o multi-query e o tamanho do chunk
- Rodar cada configuração mais de uma vez e comparar médias
- Guardar o histórico em banco (SQLite) para sobreviver a reinícios
- Filtrar o texto revogado e as linhas de cabeçalho e rodapé na indexação

## O que aprendi

_Escreva aqui, com suas palavras, em umas 5 linhas: por que dividir por artigo funcionou melhor que dividir só por
tamanho, o que a reescrita da pergunta resolve, como o re-ranking numa chamada funciona e o que a avaliação mostrou._