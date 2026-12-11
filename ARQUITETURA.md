# Arquitetura-alvo

A arquitetura de produção substitui a hipótese histórica de inferência externa. Os protótipos permanecem intactos e não são a base de pesos. Ver [ADR](docs/adr/0001-development-first.md).

## Camadas e fronteiras
| Camada | Responsabilidade | Contrato |
|---|---|---|
| Cognitive core | Cognição, raciocínio e world models | objetivos e evidências → plano verificável |
| Neural core | Tokenização, tensores, arquitetura, treino e inferência | config versionada, pesos próprios, entradas tipadas |
| Cats Models | Sete especialidades | registry, modalidade, esforço e capacidades |
| Knowledge | Memória, recuperação, biblioteca e dados | fontes, proveniência, ACL e validade temporal |
| Runtime | Router, Skills, Flowers e ferramentas | tarefa, identidade, orçamento, resultado |
| Interoperability | APIs, MCP e A2A | envelopes autenticados e versionados |
| Compute | Backends CPU/GPU e compiladores | operações portáveis com paridade numérica |
| Evaluation | Testes e validação independente | resultados assinados e gates |
| Safety | Constituição, política, auditoria, Switch Off | decisão independente antes de qualquer ação |

A política é transversal, não uma etapa que o modelo possa ignorar. Nenhum processo neural detém credenciais administrativas. O plano de controle fica separado do plano de dados. Falha de autorização implica recusa, não fallback externo.

## Primeira arquitetura
Escolher um Transformer causal denso pequeno como hipótese inicial para Neko: tokenizer treinável próprio, embeddings, normalização, atenção causal, MLP, conexões residuais, logits e amostragem. RoPE, RMSNorm, SwiGLU e atenção agrupada são candidatos de pesquisa, não escolhas já medidas. Configurar dimensões, cabeças, contexto, precisão, sementes e número de parâmetros. Testar máscaras, formas, gradientes, estabilidade, determinismo e equivalência entre inferência incremental e referência. Implementar tokenizer, checkpoint, manifesto, CLI e interfaces com tensores sintéticos antes de treinamento real. Ver [pesquisa neural](docs/architecture/NEURAL.md).
Modelos de mídia e indústria podem usar arquiteturas distintas; não impor Transformer de linguagem a todos. Compartilhamento de base própria apenas se medido. O Router não confere privilégios adicionais.

## Execução
Identidade → política → roteamento → orçamento → modelo próprio → ferramenta isolada autorizada → validação → entrega. Registrar IDs, versões e decisões sem conteúdo privado por padrão. Cada chamada filha herda o limite mais restritivo. Integração com CRM apenas por contratos de API e eventos, sem implementar seu frontend, banco ou módulos.

## Aceite inicial
Configurações reproduzíveis, testes CPU, nenhum download implícito de pesos, rede externa negada no processo de inferência, limites de recursos, cancelamento, validação de entradas e testes de isolamento.

## Organização física
A estrutura dos módulos e as dependências permitidas são normatizadas em [CODE-ORGANIZATION.md](docs/engineering/CODE-ORGANIZATION.md). A composição do runtime fica separada das operações matemáticas, cognição, segurança e armazenamento; o legado não é dependência do núcleo neural.
