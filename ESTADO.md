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
| Verificação anterior | Baseline desta etapa: 82 testes em 15,169 s, sem falhas. |
| Trabalho desta revisão | Worker neural fixo de amostragem sintética com stdin limitado, autorização e intenção obrigatórias na nova entrada, validação estrutural e aceite transacional. [Escopo e evidência](docs/safety/SUPERVISED-NEURAL.md). |
| Verificação | Python 3.13.5 CPU: 88 testes em 27,873 s; zero falhas/skips; compileall aprovado. Seis testes novos. Energia desconhecida. |
| Limitações | Zero pesos treinados; sem interpretação semântica treinada, aprovação autenticada, cache de produção, geração semântica, checkpoints de pesos treinados, aceleração GPU ou medição de energia/heap; parada cooperativa persistente local, sem serviço supervisor independente, autenticação, contenção de descendentes ou gates não contornáveis; protótipo encerra filho direto, integrado à nova entrada de amostragem; interfaces diretas permanecem restritas ao laboratório. Guard de imports estáticos, não uma fronteira de segurança. |
| Próxima ação | Avaliar fronteira autenticada, liveness, isolamento e ciclo de vida do supervisor, contenção de descendentes e extensão de inspeção supervisionada conforme necessidade; preparar contratos de treino e backends alternativos sem atualização de pesos. |
| Bloqueios futuros | Orçamento, hardware, corpus autorizado, métricas quantitativas de inteligência, medição de energia, isolamento de produção e certificações não definidos |
| Responsável da etapa | Senhor Frio; execução individual, sem alegação de delegação |

Leia [PLANO.md](PLANO.md) e [FLUXO.md](FLUXO.md). Registrar fatos observados, revisão, falhas e próxima ação. Histórico anterior permanece no Git.
