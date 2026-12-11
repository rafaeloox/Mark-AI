# Desenvolvimento e treinamento do Mark-AI

O primeiro caso de uso vai orientar a escolha do modelo, dos dados e das metas. Lex Luthor registra essas decisões com o usuário antes de estimar prazo ou custo.

| Fase | Responsável | Entrega e critério para avançar |
| --- | --- | --- |
| 1. Definir a tarefa | Lex Luthor | Registrar o público, uma entrada realista e a saída esperada. Confirmar com o usuário o que torna a resposta aceitável. |
| 2. Preparar a avaliação | Charada | Reunir exemplos representativos de uso autorizado, incluindo casos difíceis. Definir como pontuar as respostas e quais limites de qualidade, custo e latência a primeira versão deve atender. Reservar casos inéditos para o teste final. |
| 3. Construir o protótipo | Senhor Frio | Implementar o caminho completo da entrada à resposta seguindo a [arquitetura consolidada](ARQUITETURA.md#decisões-para-o-protótipo). Testar primeiro o Nemotron nos dois modos de raciocínio e comparar as respostas finais com as do Qwen nos mesmos exemplos. Medir a qualidade nos exemplos de desenvolvimento, o custo por tarefa e o tempo de resposta. Registrar a configuração para repetir a medição. |
| 4. Decidir sobre treinamento | Brainiac | Revisar erros recorrentes e testar uma correção simples, como ajustar instruções ou fornecer contexto. Se o protótipo atingir as metas, seguir para a fase 6. Se persistir um padrão de erro que exemplos de treino possam corrigir, registrar a hipótese, o ganho mínimo esperado e o orçamento do experimento. |
| 5. Ajustar o modelo, se indicado | Brainiac | Revisar e versionar os exemplos. Separar treino, validação e teste por origem, evitando duplicatas entre conjuntos. Fazer um ajuste fino piloto dentro do orçamento e selecionar a configuração pela validação. Registrar modelo de origem, parâmetros, custo e resultado. Levar o candidato à fase 6 se alcançar o ganho esperado. Caso contrário, manter a referência e rever a hipótese. |
| 6. Validar e liberar o piloto | Charada | Testar a versão candidata em casos reservados, verificar regressões e comparar com a referência sob as mesmas condições. Se cumprir os critérios da fase 2, Senhor Frio prepara o piloto com monitoramento de erros, custo e latência e um procedimento de reversão. Se falhar, reabrir a fase ligada ao problema. |

## Execução por janela

Divida cada fase em entregas que possam ser verificadas em uma sessão, seguindo o [fluxo por janela](FLUXO.md). Registre no [estado do projeto](ESTADO.md) a entrega concluída e a próxima ação. Se um experimento continuar fora da sessão, anote seu identificador, a versão dos dados e onde consultar os resultados. Na retomada, confira o estado da execução antes de disparar outra.
