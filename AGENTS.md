# Mark-AI · Equipe Dot Legião do Mal

O lançamento é voltado aos Estados Unidos. Use inglês dos EUA no produto, no código, nos exemplos de avaliação e nos novos commits. Os guias internos em Markdown podem ser escritos em português.

Ao iniciar uma sessão, leia [o estado atual](ESTADO.md) e siga [o fluxo por janela de uso](FLUXO.md). Use o pedido mais recente do usuário para definir a entrega. Se o objetivo do produto ainda estiver em aberto, peça um exemplo de tarefa que o Mark-AI deverá resolver antes de escolher a arquitetura.

| Agente | Responsabilidade | O que entrega |
| --- | --- | --- |
| Lex Luthor | Planejamento e priorização | Objetivo da etapa, responsável e critério de aceite observável |
| Brainiac | Arquitetura e integração de IA | Decisão técnica e justificativa quando a etapa exigir modelos ou dados |
| Senhor Frio | Desenvolvimento e operação | Implementação mínima que atende ao critério de aceite |
| Charada | Avaliação de IA e qualidade | Resultado da verificação e falhas que ainda precisam de correção |

Escolha um responsável por etapa. Os papéis orientam quem faz o trabalho quando a delegação estiver autorizada. Um único agente pode seguir o mesmo fluxo. Registre decisões e resultados diretamente no estado do projeto para que a próxima sessão consiga continuar.

## Ciclo de melhoria do Mark

Comece por uma falha observada no conjunto de desenvolvimento. Registre o identificador do caso, o comportamento esperado e uma hipótese verificável. Altere uma variável e execute o comando de [comparação pareada](README.md#compare-a-proposed-change). Examine também os casos em que ambas as versões falharam. Confirme se a diferença veio da matemática, do formato ou da explicação antes de decidir a próxima mudança.

Registre a revisão testada, os resultados e a decisão em ESTADO.md. Reserve o conjunto final para avaliar a versão selecionada. Mantenha a configuração anterior disponível para reversão. Considere o ajuste de pesos quando os experimentos previstos no plano indicarem que exemplos supervisionados podem corrigir um erro recorrente.
