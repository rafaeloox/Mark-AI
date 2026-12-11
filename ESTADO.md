# Estado do Mark-AI

| Campo | Registro |
|---|---|
| Data | 11/12/2026 |
| Escopo aprovado | Sete Cats Models próprios, Flowers, Skills, cognição, treinamento, interoperabilidade, ciência, indústria e segurança |
| Cronograma | Desenvolvimento agora; treinamento previsto fim/2027; lançamento pretendido 2030 |
| Meta neural | 600 trilhões de pesos únicos treinados; objetivo expandido 1,8 quadrilhão; [ADR 0002](docs/adr/0002-neural-scale.md). Viabilidade física em escala não demonstrada. |
| Infraestrutura | CPU-first; investimento de escala adiado até capacidade financeira |
| Base anterior | Catálogo, permissões, tokenizer, decoder causal sintético de 2.736 parâmetros, manifestos de escala, backend tensorial, orçamento computacional, contratos de intenção e evidência; inferência externa desativada |
| Trabalho desta revisão | KV cache por tarefa, inferência incremental, reutilização de operações de atenção/feed-forward e integração ao runtime de laboratório. [Escopo e evidência](docs/architecture/INCREMENTAL.md) |
| Verificação | Python 3.13.5 CPU: baseline 50 testes (5.552 s), revisão 56 testes (5.010 s), sem falhas/skips. Prefixos de 16 tokens: 143.712 para 46.992 unidades proxy, logits idênticos; cache lógico 2.048 bytes. |
| Limitações | Zero pesos treinados; sem interpretação semântica treinada, aprovação autenticada, cache de produção, geração, checkpoint loader, aceleração GPU ou medição de energia/heap; supervisor cooperativo. Guard de imports estáticos, não uma fronteira de segurança. |
| Próxima ação | Amostragem limitada em neural/ e checkpoint sintético em storage/ com validação de integridade e formas; supervisor independente persistente e integração de intenção antes de serviço. |
| Bloqueios futuros | Orçamento, hardware, corpus autorizado, métricas quantitativas de inteligência, medição de energia, isolamento de produção e certificações não definidos |
| Responsável da etapa | Senhor Frio; execução individual, sem alegação de delegação |

Leia [PLANO.md](PLANO.md) e [FLUXO.md](FLUXO.md). Registrar fatos observados, revisão, falhas e próxima ação. Histórico anterior permanece no Git.
