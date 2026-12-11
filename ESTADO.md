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
| Trabalho desta revisão | Revisão crítica de stack, alternativas e limitações atuais; critérios permanentes de seleção, implementação e evidência em [TECHNICAL-REVIEW.md](docs/engineering/TECHNICAL-REVIEW.md). Revisão exclusivamente documental; sem nova execução da suíte, instalação ou adoção de framework. |
| Limitações | Zero pesos treinados; sem interpretação semântica treinada, aprovação autenticada, cache de produção, geração semântica, checkpoints de pesos treinados, aceleração GPU ou medição de energia/heap; parada cooperativa persistente local, sem serviço supervisor independente, autenticação, interrupção forçada ou gates não contornáveis. Guard de imports estáticos, não uma fronteira de segurança. |
| Próxima ação | Comparar supervisor em processo separado, controle persistente e contenção Linux; implementar menor protótipo verificável com ciclo de vida limitado, teste de falhas e latência de parada medida. Tornar gates obrigatórios antes de serviço. Pipeline de treinamento somente em desenvolvimento até autorização. |
| Bloqueios futuros | Orçamento, hardware, corpus autorizado, métricas quantitativas de inteligência, medição de energia, isolamento de produção e certificações não definidos |
| Responsável da etapa | Senhor Frio; execução individual, sem alegação de delegação |

Leia [PLANO.md](PLANO.md) e [FLUXO.md](FLUXO.md). Registrar fatos observados, revisão, falhas e próxima ação. Histórico anterior permanece no Git.
