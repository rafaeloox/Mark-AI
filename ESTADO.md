# Estado do Mark-AI

| Campo | Registro |
|---|---|
| Data | 11/12/2026 |
| Escopo aprovado | Sete Cats Models próprios, Flowers, Skills, cognição, treinamento, interoperabilidade, ciência, indústria e segurança |
| Cronograma | Desenvolvimento agora; treinamento previsto fim/2027; lançamento pretendido 2030 |
| Meta neural | 600 trilhões de pesos únicos treinados; objetivo expandido 1,8 quadrilhão; [ADR 0002](docs/adr/0002-neural-scale.md). Viabilidade física em escala não demonstrada. |
| Infraestrutura | CPU-first; investimento de escala adiado até capacidade financeira |
| Base anterior | Catálogo, permissões, tokenizer, decoder causal sintético de 2.736 parâmetros, manifestos de escala, backend tensorial, orçamento computacional, contratos de intenção e evidência; inferência externa desativada |
| Revisão anterior | Reconciliação de registros bloqueados sem reciclagem de identidades. |
| Verificação anterior | Baseline desta etapa: 120 testes em 28,507 s, sem falhas. |
| Trabalho desta revisão | Referência FP64 de entropia cruzada e derivadas de logits; plano dry-run com alvos deslocados, orçamento agregado e cancelamento. Comparação NumPy/PyTorch. [Escopo e evidência](docs/training/TRAINING.md). |
| Verificação | Python 3.13.5 Linux CPU: 128 testes em 27,410 s, zero falhas/skips; compileall aprovado. Comparação FP64 de 64×259 logits: erros absolutos máximos de perda 3,55e-15 NumPy e 8,88e-16 PyTorch; gradientes 1,11e-16 ambos. Sem medição de energia/desempenho comparativo. |
| Limitações | Zero pesos treinados; sem interpretação semântica treinada, aprovação autenticada, cache de produção, geração semântica, checkpoints de pesos treinados, aceleração GPU ou medição de energia/heap; parada cooperativa persistente local, com interface administrativa local autenticada por UID, sem serviço de execução com privilégio independente, MFA, lease contínuo/aceite atômico com liveness, contenção de descendentes ou gates não contornáveis; liveness por snapshots obrigatório na nova entrada supervisionada; protótipo encerra filho direto, integrado à nova entrada de amostragem; interfaces diretas permanecem restritas ao laboratório. Guard de imports estáticos, não uma fronteira de segurança. |
| Próxima ação | Referência de gradientes de parâmetros e diferenciação automática comparativa em fixtures sintéticas, sem atualizar pesos; avaliar backends alternativos e custo de recursos. Antes de produção: leases/identidade independente, rotação segura de epochs sem replay, contenção de descendentes, privilégios separados e liveness orientado a eventos. |
| Bloqueios futuros | Orçamento, hardware, corpus autorizado, métricas quantitativas de inteligência, medição de energia, isolamento de produção e certificações não definidos |
| Responsável da etapa | Senhor Frio; execução individual, sem alegação de delegação |

Leia [PLANO.md](PLANO.md) e [FLUXO.md](FLUXO.md). Registrar fatos observados, revisão, falhas e próxima ação. Histórico anterior permanece no Git.
