# Estado do Mark-AI

| Campo | Registro |
|---|---|
| Data | 11/12/2026 |
| Escopo aprovado | Sete Cats Models próprios, Flowers, Skills, cognição, treinamento, interoperabilidade, ciência, indústria e segurança |
| Cronograma | Desenvolvimento agora; treinamento previsto fim/2027; lançamento pretendido 2030 |
| Meta neural | 600 trilhões de pesos únicos treinados; objetivo expandido 1,8 quadrilhão; [ADR 0002](docs/adr/0002-neural-scale.md). Viabilidade física em escala não demonstrada. |
| Infraestrutura | CPU-first; investimento de escala adiado até capacidade financeira |
| Base anterior | Catálogo, permissões, tokenizer, decoder causal sintético de 2.736 parâmetros, manifestos de escala, backend tensorial, orçamento computacional, contratos de intenção e evidência; inferência externa desativada |
| Revisão anterior | Controle persistente e inspeção guardada; critérios por função e microbenchmark de custo das verificações em [TECHNICAL-REVIEW.md](docs/engineering/TECHNICAL-REVIEW.md). |
| Verificação anterior | Baseline desta etapa: 74 testes em 7,894 s, sem falhas. |
| Trabalho desta revisão | Supervisor local de subprocesso POSIX com limite de saída, deadline experimental, encerramento de filho direto, aceite transacional contra parada; [evidência e limitações](docs/safety/PROCESS-SUPERVISOR.md). |
| Verificação | Python 3.13.5 CPU: 82 testes em 16,921 s; zero falhas/skips; compileall aprovado. Cinco repetições locais de parada com filho ocioso: mediana 20,354 ms, máximo 26,260 ms. Energia desconhecida. |
| Limitações | Zero pesos treinados; sem interpretação semântica treinada, aprovação autenticada, cache de produção, geração semântica, checkpoints de pesos treinados, aceleração GPU ou medição de energia/heap; parada cooperativa persistente local, sem serviço supervisor independente, autenticação, contenção de descendentes ou gates não contornáveis; protótipo encerra filho direto, sem integração neural. Guard de imports estáticos, não uma fronteira de segurança. |
| Próxima ação | Worker neural fixo e tipado, autorização/intenção obrigatórias, IPC limitado e verificação de saídas pelo supervisor; avaliar serviço autenticado, contenção de recursos, recuperação de falha do supervisor, descendentes e ciclo de vida antes de serviço. |
| Bloqueios futuros | Orçamento, hardware, corpus autorizado, métricas quantitativas de inteligência, medição de energia, isolamento de produção e certificações não definidos |
| Responsável da etapa | Senhor Frio; execução individual, sem alegação de delegação |

Leia [PLANO.md](PLANO.md) e [FLUXO.md](FLUXO.md). Registrar fatos observados, revisão, falhas e próxima ação. Histórico anterior permanece no Git.
