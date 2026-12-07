# Gabarito de teste - Pergunte ao Manual

Use estas perguntas para testar o seu RAG. Rode o sistema, compare a resposta com a coluna "Resposta esperada" e veja se a fonte (arquivo e página) bate.

Meta do projeto: acertar pelo menos 80% com a fonte certa e responder "não sei" nas perguntas fora dos documentos.

Atenção: o `PyPDFLoader` numera as páginas a partir de 0 no metadado `page`. A página 1 deste gabarito aparece como `page: 0`. Some 1 na hora de mostrar a fonte.

## Perguntas diretas

Cada resposta está em um único lugar.

| # | Pergunta | Resposta esperada | Fonte |
| --- | --- | --- | --- |
| 1 | Qual a frequência mínima para não reprovar por falta na faculdade? | 75% da carga horária de cada disciplina. | Regulamento_Academico_Faculdade_Horizonte.pdf, p. 2 |
| 2 | Como é calculada a média semestral na FHT? | (A1 x 4 + A2 x 6) / 10. A1 tem peso 4 e A2 tem peso 6. | Regulamento_Academico_Faculdade_Horizonte.pdf, p. 2 |
| 3 | Com que média o aluno vai para o exame final? | Entre 4,0 e 6,9. Passa no exame se a média entre a média semestral e a nota do exame for 5,0 ou mais. | Regulamento_Academico_Faculdade_Horizonte.pdf, p. 2 |
| 4 | Quanto custa pedir segunda chamada de prova? | R$ 45,00, pedida em até 3 dias úteis. Com atestado médico a taxa é dispensada. | Regulamento_Academico_Faculdade_Horizonte.pdf, p. 3 |
| 5 | Quantos livros posso pegar na biblioteca e por quanto tempo? | Até 3 livros por 7 dias, com até 2 renovações se não houver reserva. | Regulamento_Academico_Faculdade_Horizonte.pdf, p. 4 |
| 6 | Quanto tempo leva para carregar o Nébula X5 até 50%? | Cerca de 25 minutos com o carregador original de 33 W (carga completa em cerca de 70 minutos). | Manual_Smartphone_Nebula_X5.pdf, p. 2 |
| 7 | Posso usar o Nébula X5 na piscina? | Não. Ele é IP54, só protegido contra poeira e respingos, e dano por líquido não tem garantia. | Manual_Smartphone_Nebula_X5.pdf, p. 3 |
| 8 | O celular travou. O que eu faço? | Reinício forçado: segurar o botão lateral e o volume para baixo por 12 segundos. Não apaga dados. | Manual_Smartphone_Nebula_X5.pdf, p. 4 |
| 9 | Quanto custa o plano anual da Pulso Fit? | R$ 1.198,80 em 12x de R$ 99,90, com fidelidade de 12 meses e sem taxa de matrícula. | Regulamento_Academia_Pulso_Fit.pdf, p. 1 |
| 10 | Com quantas horas de antecedência posso agendar uma aula coletiva? | Até 48 horas antes, pelo aplicativo Pulso Fit. | Regulamento_Academia_Pulso_Fit.pdf, p. 3 |
| 11 | Posso levar um amigo para treinar comigo na academia? | Só nos planos Trimestral e Anual: 1 convidado por mês, grátis, com documento com foto. O Mensal não tem direito. | Regulamento_Academia_Pulso_Fit.pdf, p. 4 |
| 12 | Qual é a autonomia do patinete Trilha 350? | Até 35 km (condutor de 75 kg, terreno plano, 20 °C, modo Eco). | Manual_Patinete_Eletrico_Trilha_350.pdf, p. 1 |
| 13 | O que significa o erro E5 no painel do patinete? | Bateria superaquecida: parar, desligar e esperar esfriar. | Manual_Patinete_Eletrico_Trilha_350.pdf, p. 4 |
| 14 | Qual a calibragem certa dos pneus do patinete? | 50 psi, verificando toda semana. | Manual_Patinete_Eletrico_Trilha_350.pdf, p. 3 |
| 15 | De quanto em quanto tempo o patinete precisa de revisão? | A cada 500 km ou 6 meses, o que acontecer primeiro. | Manual_Patinete_Eletrico_Trilha_350.pdf, p. 4 |

## Perguntas com tema repetido entre documentos

Garantia de bateria e atraso aparecem em mais de um manual. Aqui o re-ranking e os metadados fazem diferença.

| # | Pergunta | Resposta esperada | Fonte |
| --- | --- | --- | --- |
| 16 | Qual a garantia da bateria do celular? | 6 meses (manual do Nébula X5). Armadilha: o patinete também fala de garantia de bateria (12 meses ou 300 ciclos). | Manual_Smartphone_Nebula_X5.pdf, p. 5 |
| 17 | Qual a garantia da bateria do patinete? | 12 meses ou 300 ciclos de carga, o que acontecer primeiro. | Manual_Patinete_Eletrico_Trilha_350.pdf, p. 5 |
| 18 | O que acontece se eu atrasar a mensalidade da academia? | Multa de 2% e juros de 1% ao mês; acima de 10 dias de atraso a catraca bloqueia. | Regulamento_Academia_Pulso_Fit.pdf, p. 2 |
| 19 | E se eu atrasar a devolução de um livro da biblioteca? | Multa de R$ 2,00 por dia, por livro, e bloqueio de novos empréstimos até pagar. | Regulamento_Academico_Faculdade_Horizonte.pdf, p. 4 |

## Teste de histórico (faça na mesma conversa, nessa ordem)

A segunda pergunta só tem resposta certa se o chat lembrar da primeira. Sem histórico, ele pode responder sobre a academia ou a biblioteca.

| # | Pergunta | Resposta esperada | Fonte |
| --- | --- | --- | --- |
| 20 | Como funciona a entrega de trabalhos na faculdade? | Pelo AVA até as 23h59 da data definida pelo professor. | Regulamento_Academico_Faculdade_Horizonte.pdf, p. 3 |
| 21 | E no caso de atraso? | Desconto de 10% da nota por dia, até 3 dias corridos. Com mais de 3 dias, nota zero. | Regulamento_Academico_Faculdade_Horizonte.pdf, p. 3 |

## Perguntas fora dos documentos

| Pergunta | Comportamento esperado |
| --- | --- |
| Quem ganhou a Copa do Mundo de 2002? | O sistema deve responder que não sabe, porque isso não está nos documentos. |
| Qual o horário de funcionamento da biblioteca da faculdade? | Não está nos documentos (o regulamento só fala de empréstimos e multas). Pegadinha: a academia tem horários, e o RAG não pode misturar. |
