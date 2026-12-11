# Trabalho por janela de uso

O objetivo é concluir uma etapa verificável e preservar margem para salvar o trabalho. Estes guias orientam decisões durante a sessão. A plataforma controla as cotas e a renovação.

## Ao iniciar

1. Leia [ESTADO.md](ESTADO.md). Confira a branch, o último commit e as alterações locais com `git status --short --branch` e `git log -1 --oneline`.
2. Consulte o saldo e o horário de renovação se estiverem visíveis. Quando a plataforma informar tanto o limite da janela quanto o semanal, considere o mais restritivo. Registre “desconhecido” para qualquer informação indisponível.
3. Escolha uma etapa que caiba na janela, com um responsável e uma verificação objetiva. Por exemplo, para uma mudança na API, descreva uma entrada e a resposta esperada antes de implementar.

## Durante a execução

| Sinal observado | Decisão |
| --- | --- |
| Saldo conhecido e suficiente para executar, verificar e registrar | Trabalhe em uma etapa. Reavalie o saldo antes de iniciar outra ou delegar. |
| Restam 20% ou menos de uma cota, ou há aviso de limite próximo | Use a margem para verificar o que já foi feito, salvar e atualizar o estado. Pause as novas etapas. |
| Saldo desconhecido | Trabalhe em blocos curtos, um por vez. Faça um registro antes de operações demoradas e ao concluir cada bloco. |
| Limite atingido ou operação interrompida | Retome a partir do último registro disponível quando houver uma nova janela. Confira se a operação terminou antes de repeti-la. |

A reserva inicial de 20% é uma convenção ajustável da equipe. Antecipe a pausa se a próxima operação puder consumir a margem. Evite acionar toda a equipe para uma tarefa individual. Reutilize resultados já verificados e registre o motivo antes de repetir uma operação cara.

## Ao pausar e retomar

Atualize [ESTADO.md](ESTADO.md) com o resultado, a verificação efetivamente executada, os arquivos ou commits relevantes e uma próxima ação específica. Se houver trabalho parcial, indique a branch e onde ele está salvo. Para retomar em outro ambiente, confirme que as alterações necessárias estão disponíveis nele.

Na retomada, compare o registro com o estado real da branch. Execute primeiro a próxima ação pendente. Se o horário de renovação for desconhecido, confira a disponibilidade na plataforma ao voltar.
