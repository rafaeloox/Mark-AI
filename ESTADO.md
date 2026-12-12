# Estado do Mark-AI

| Campo | Registro |
|---|---|
| Data | 11/12/2026 |
| Escopo aprovado | Sete Cats Models próprios, Flowers, Skills, cognição, treinamento, interoperabilidade, ciência, indústria e segurança |
| Cronograma | Desenvolvimento agora; treinamento previsto fim/2027; lançamento pretendido 2030 |
| Meta neural | 600 trilhões de pesos únicos treinados; objetivo expandido 1,8 quadrilhão; [ADR 0002](docs/adr/0002-neural-scale.md). Viabilidade física em escala não demonstrada. |
| Infraestrutura | CPU-first; investimento de escala adiado até capacidade financeira |
| Base anterior | Catálogo, permissões, tokenizer, decoder causal sintético de 2.736 parâmetros, manifestos de escala, backend tensorial, orçamento computacional, contratos de intenção e evidência; inferência externa desativada |
| Revisão anterior | Laboratório de gradientes completos com PyTorch e JAX (PR #22). |
| Verificação anterior | Baseline recuperada parcialmente: 13 testes de treinamento/gradientes aprovados em 5,524 s. |
| Trabalho desta revisão | Correção da perda saturada, objetivo em lote, junção tensorial de cabeças e contexto de gradientes PyTorch. Candidata em draft, sem aprovação integral. [Escopo e evidência](docs/training/TRAINING.md). |
| Verificação | 18 testes direcionados em 7,600 s, zero falhas/skips na execução final; compileall do subconjunto aprovado. Medianas Torch 4,479→4,096 ms e JAX 305,700→221,766 ms; RSS JAX aumentou. CI completa pendente; energia desconhecida. |
| Limitações | Zero pesos treinados; sem interpretação semântica treinada, aprovação autenticada, cache de produção, geração semântica, checkpoints de pesos treinados, aceleração GPU ou medição de energia/heap; parada cooperativa persistente local, com interface administrativa local autenticada por UID, sem serviço de execução com privilégio independente, MFA, lease contínuo/aceite atômico com liveness, contenção de descendentes ou gates não contornáveis; liveness por snapshots obrigatório na nova entrada supervisionada; protótipo encerra filho direto, integrado à nova entrada de amostragem; interfaces diretas permanecem restritas ao laboratório. Guard de imports estáticos, não uma fronteira de segurança. |
| Próxima ação | Recuperar checkout integral, revisar consumidores do TensorBackend e executar toda a CI antes de mesclar. Investigar memória JAX, orçamento backward/ativações, supervisão de gradientes e dependências reproduzíveis; sem atualizar pesos. |
| Bloqueios futuros | Orçamento, hardware, corpus autorizado, métricas quantitativas de inteligência, medição de energia, isolamento de produção e certificações não definidos |
| Responsável da etapa | Senhor Frio; execução individual, sem alegação de delegação |

Leia [PLANO.md](PLANO.md) e [FLUXO.md](FLUXO.md). Registrar fatos observados, revisão, falhas e próxima ação. Histórico anterior permanece no Git.
