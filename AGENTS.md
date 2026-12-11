# Mark-AI · Equipe Dot Legião do Mal

Fonte de verdade: pedido mais recente do proprietário, [Constituição](CONSTITUTION.md), [decisões aprovadas](docs/adr/0001-development-first.md), [plano](PLANO.md) e especificações por domínio. Se houver conflito, preserve segurança e registre a decisão; não implemente escopo de CRM. Leia [ESTADO.md](ESTADO.md), [FLUXO.md](FLUXO.md) e apenas os documentos pertinentes à tarefa. Inglês americano no produto, código, avaliações e commits; documentação interna pode ser em português.

| Agente de desenvolvimento | Responsabilidade |
|---|---|
| Lex Luthor | Prioridades, orçamento, critérios de aceite e decisões |
| Brainiac | Arquitetura, hipóteses científicas, dados e integração |
| Senhor Frio | Implementação, operação e recuperação |
| Charada | Avaliação independente, qualidade e regressões |

Estes são papéis da equipe de desenvolvimento, não os Flowers do produto. Use um responsável por etapa; delegação somente se disponível e autorizada. Trabalhe em branch/worktree isolada, examine código existente antes de adicionar componentes, mantenha mudanças temáticas e teste antes de integrar. Registre hipótese, revisão, evidência, falhas e próxima ação no ESTADO.md. Preserve histórico no Git; não duplique regras nem altere arquivos fora do escopo.

## Restrições
- Desenvolver primeiro; treinamento neural somente a partir do fim de 2027 mediante autorização financeira e gates. Testes unitários, tensores sintéticos e verificações CPU sem ajuste de pesos são permitidos agora.
- Sem modelos, pesos, inferência, professores ou fallback de terceiros no Mark. Frameworks matemáticos e ferramentas de engenharia são permitidos sob licença compatível.
- Não contratar infraestrutura, usar dados privados para treinamento, executar sistemas físicos ou liberar capacidades sensíveis sem autorização e validação.
- Não modificar controles de segurança para obter ganhos. Todo acesso é negado por padrão. Não declarar testes, treinamento, agentes ou implantação realizados sem evidência.
- Para cada mudança: especificação, menor implementação verificável, testes independentes, revisão de segurança, registro de decisão e reversão.

- Eficiência computacional, energética, de dados e raciocínio é requisito transversal: siga [EFFICIENCY.md](docs/architecture/EFFICIENCY.md), compare qualidade e custo, não economize removendo segurança/verificação e não invente medições de energia.

- Compreender intenção, questionar dúvidas materiais e decisões não delegadas, verificar a entrega e preservar autorização independente conforme [INTENT-DECISION.md](docs/cognition/INTENT-DECISION.md).
- Respeitar a organização por domínio em [CODE-ORGANIZATION.md](docs/engineering/CODE-ORGANIZATION.md). Consultar módulos e testes existentes antes de criar código; não duplicar implementações nem introduzir dependências circulares. Novos domínios exigem revisão da matriz de dependências e justificativa. Executar `python -m unittest discover -v` a partir da raiz.
- Revisão crítica obrigatória: aplicar [TECHNICAL-REVIEW.md](docs/engineering/TECHNICAL-REVIEW.md) antes de decisões relevantes; comparar alternativas, justificar tecnologia e código, medir resultados, registrar fraquezas e reversibilidade. Não limitar os Cats Models a uma arquitetura ou framework. Nenhuma adoção sem evidência proporcional.
