# Estado do Mark-AI

| Campo | Registro |
|---|---|
| Data | 11/12/2026 |
| Escopo aprovado | Sete Cats Models próprios, Flowers, Skills, cognição, treinamento, interoperabilidade, ciência, indústria e segurança |
| Cronograma | Desenvolvimento agora; treinamento previsto fim/2027; lançamento pretendido 2030 |
| Meta neural | 600 trilhões de pesos únicos treinados; objetivo expandido 1,8 quadrilhão; [ADR 0002](docs/adr/0002-neural-scale.md). Viabilidade física em escala não demonstrada. |
| Infraestrutura | CPU-first; investimento de escala adiado até capacidade financeira |
| Base anterior | Catálogo, permissões, tokenizer, decoder causal sintético de 2.736 parâmetros, manifestos de escala, backend tensorial, orçamento computacional, contratos de intenção e evidência; inferência externa desativada |
| Revisão anterior | Controle persistente SQLite de parada S1/S7, comando de operador em processo separado, gate estruturado de intenção e verificação numérica em inspect_verified. [Escopo e evidência](docs/safety/PERSISTENT-CONTROL.md). |
| Verificação anterior | Python 3.13.5 CPU: baseline 66 testes em 4,822 s; revisão 74 testes em 8,805 s; sem falhas/skips. Compileall aprovado. |
| Trabalho desta revisão | Critérios por função e revisão crítica do caminho de parada. Microbenchmark local de 5×1.000 verificações por profundidade; nível 1: mediana 0,257 µs em memória vs 113,046 µs SQLite. Não são controles equivalentes; energia e latência de desligamento não medidas. Fonte conferida com main. [Evidência e próximos riscos](docs/engineering/TECHNICAL-REVIEW.md). Sem alterações de código ou nova execução da suíte completa. |
| Limitações | Zero pesos treinados; sem interpretação semântica treinada, aprovação autenticada, cache de produção, geração semântica, checkpoints de pesos treinados, aceleração GPU ou medição de energia/heap; parada cooperativa persistente local, sem serviço supervisor independente, autenticação, interrupção forçada ou gates não contornáveis. Guard de imports estáticos, não uma fronteira de segurança. |
| Próxima ação | Projetar ciclo admissão→autorização→execução→verificação→publicação→retirada, comparar controle independente com IPC e leases/polling limitado, testar perda do controlador, corridas, latência de parada e custo CPU; gates obrigatórios antes de serviço. |
| Bloqueios futuros | Orçamento, hardware, corpus autorizado, métricas quantitativas de inteligência, medição de energia, isolamento de produção e certificações não definidos |
| Responsável da etapa | Senhor Frio; execução individual, sem alegação de delegação |

Leia [PLANO.md](PLANO.md) e [FLUXO.md](FLUXO.md). Registrar fatos observados, revisão, falhas e próxima ação. Histórico anterior permanece no Git.
