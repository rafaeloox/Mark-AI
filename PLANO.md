# Plano diretor — 2030

Aprovado pelo proprietário em 11/12/2026. O foco imediato é desenvolvimento; treinamento neural efetivo somente no fim de 2027, condicionado à disponibilidade financeira e aos gates. Infraestrutura paga de escala somente quando a empresa puder sustentá-la. Não comprar ou contratar recursos por conta própria.

| Fase | Janela indicativa | Entrega | Gate para avançar |
|---|---|---|---|
| 0 | Dez/2026 | Documentação consolidada e inventário de legado | nomes, escopo, decisões, referências coerentes |
| 1 | Jan–mar/2027 | Núcleo CPU: interfaces, tokenizer, matemática, arquitetura, política e cancelamento | testes unitários, propriedades e isolamento |
| 2 | Abr–jun/2027 | Runtime, inferência com pesos sintéticos, memória, dados e avaliação | paridade numérica, manifests, sem dependência de IA externa |
| 3 | Jul–set/2027 | Router, Skills, Flowers, protocolos, adaptadores compute e APIs | testes contratuais, permissões, orçamento, falhas recuperáveis |
| 4 | Out–nov/2027 | Pipelines de treino e arquiteturas candidatas, mídia/indústria em simulação | dry-runs CPU, dados autorizados, revisão de segurança, orçamento explícito |
| 5 | Fim/2027 | Primeiro treinamento próprio pequeno | autorização financeira, hardware disponível, licença, plano reproduzível, Switch Off validado |
| 6 | 2028 | Escalar Neko e especializações por resultados | ganhos em avaliações reservadas, custo e segurança aceitáveis |
| 7 | 2029 | Pilotos internos, integração CRM, otimização e auditorias | tarefas reais autorizadas, testes independentes, rollback |
| 8 | 2030 | Lançamento seletivo | gates de produto, conformidade, qualidade, custo e segurança |

Datas são metas, não garantia. Se o financiamento faltar, continuar desenvolvimento e avaliação em CPU; não substituir o Mark por IA alugada. Não prometer certificação industrial, médica ou de condução em 2030. Ver [gates de avaliação](docs/evaluation/RELEASE-GATES.md) e [custos](docs/finance/COMPUTE-BUDGET.md).

## Meta neural estratégica
Objetivo 2030: 600 trilhões de parâmetros únicos efetivamente treinados no ecossistema, buscando 1,8 quadrilhão. Não é garantia de viabilidade nem mero limite de endereçamento. Aplicar [ADR 0002](docs/adr/0002-neural-scale.md) e [especificação de escala](docs/architecture/SCALING.md); metas intermediárias, recursos e resultados exigem evidência. Lançamento seletivo continua condicionado aos gates.

## Ordem do trabalho
Começar por interfaces e segurança mínima, núcleo matemático e tokenizer, representação neural, runtime, roteamento, aquisição de dados, agentes e ferramentas. Pesquisa de Isaac pode reaproveitar matemática exata existente. Ravena, Minnie e mídia evoluem em trilhas com contratos comuns. Uma hipótese, uma variável, um teste por etapa. Atualizar ESTADO.md com evidência e próxima ação.
