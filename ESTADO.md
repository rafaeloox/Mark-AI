# Estado do Mark-AI

| Campo | Registro |
|---|---|
| Data | 11/12/2026 |
| Escopo aprovado | Sete Cats Models próprios, Flowers, Skills, cognição, treinamento, interoperabilidade, ciência, indústria e segurança |
| Cronograma | Desenvolvimento agora; treinamento previsto fim/2027; lançamento pretendido 2030 |
| Meta neural | 600 trilhões de pesos únicos treinados; objetivo expandido 1,8 quadrilhão; [ADR 0002](docs/adr/0002-neural-scale.md). Viabilidade física em escala não demonstrada. |
| Infraestrutura | CPU-first; investimento de escala adiado até capacidade financeira |
| Base anterior | Catálogo, permissões, tokenizer, decoder causal sintético de 2.736 parâmetros, manifestos de escala, backend tensorial, orçamento computacional, contratos de intenção e evidência; inferência externa desativada |
| Revisão anterior | Referência FP64 de entropia cruzada, derivadas dos logits e plano dry-run. |
| Verificação anterior | Baseline desta etapa: 128 testes em 29,166 s, sem falhas. |
| Trabalho desta revisão | Adapter diferenciável compartilhado e gradientes completos dos parâmetros sintéticos com PyTorch e JAX, embeddings atados, comparação com diferenças finitas. [Escopo e evidência](docs/training/TRAINING.md). |
| Verificação | Python 3.13.5 Linux CPU: 133 testes em 32,622 s, zero falhas/skips; compileall aprovado. 2736 gradientes: diferença máxima Torch/JAX 3,33e-16. Medianas warm 4,709 ms Torch e 329,907 ms JAX sem jit, workload pequeno; energia desconhecida. |
| Limitações | Zero pesos treinados; sem interpretação semântica treinada, aprovação autenticada, cache de produção, geração semântica, checkpoints de pesos treinados, aceleração GPU ou medição de energia/heap; parada cooperativa persistente local, com interface administrativa local autenticada por UID, sem serviço de execução com privilégio independente, MFA, lease contínuo/aceite atômico com liveness, contenção de descendentes ou gates não contornáveis; liveness por snapshots obrigatório na nova entrada supervisionada; protótipo encerra filho direto, integrado à nova entrada de amostragem; interfaces diretas permanecem restritas ao laboratório. Guard de imports estáticos, não uma fronteira de segurança. |
| Próxima ação | Validar matemática de otimizadores sem alteração de pesos, orçamento de backward/ativações, backends vetorizados/compilados e precisão; preservar oráculo FP64. Antes de produção: leases/identidade independente, rotação segura de epochs sem replay, contenção de descendentes, privilégios separados e liveness orientado a eventos. |
| Bloqueios futuros | Orçamento, hardware, corpus autorizado, métricas quantitativas de inteligência, medição de energia, isolamento de produção e certificações não definidos |
| Responsável da etapa | Senhor Frio; execução individual, sem alegação de delegação |

Leia [PLANO.md](PLANO.md) e [FLUXO.md](FLUXO.md). Registrar fatos observados, revisão, falhas e próxima ação. Histórico anterior permanece no Git.
