# Estado do Mark-AI

| Campo | Registro |
|---|---|
| Data | 11/12/2026 |
| Escopo aprovado | Sete Cats Models próprios, Flowers, Skills, cognição, treinamento, interoperabilidade, ciência, indústria e segurança |
| Cronograma | Desenvolvimento agora; treinamento previsto fim/2027; lançamento pretendido 2030 |
| Meta neural | 600 trilhões de pesos únicos treinados; objetivo expandido 1,8 quadrilhão; [ADR 0002](docs/adr/0002-neural-scale.md). Viabilidade física em escala não demonstrada. |
| Infraestrutura | CPU-first; investimento de escala adiado até capacidade financeira |
| Base anterior | Catálogo, permissões, tokenizer, decoder causal sintético de 2.736 parâmetros, manifestos de escala, backend tensorial, orçamento computacional, contratos de intenção e evidência; inferência externa desativada |
| Trabalho desta revisão | Reorganização por domínio, testes em pacote próprio, isolamento de experimentos, extração da matemática exata, compatibilidade de comandos históricos, regras de dependência e .gitignore. [Especificação](docs/engineering/CODE-ORGANIZATION.md) |
| Verificação | Python 3.13.5 CPU: antes da mudança 47 testes passaram (4.501 s); após a reorganização e três novos testes de arquitetura, 50 passaram (5.323 s), sem falhas/skips. Compileall, CLI models/tokenize e Isaac modexp também passaram. |
| Limitações | Zero pesos treinados; sem interpretação semântica treinada, aprovação autenticada, KV cache, geração, checkpoint loader, aceleração GPU ou medição de energia/heap; supervisor cooperativo. Guard de imports estáticos, não uma fronteira de segurança. |
| Próxima ação | KV cache e inferência incremental em neural/ e compute/ com paridade independente multi-token; amostragem limitada, checkpoint sintético em storage/ e supervisor independente persistente; integrar intenção antes de serviço. |
| Bloqueios futuros | Orçamento, hardware, corpus autorizado, métricas quantitativas de inteligência, medição de energia, isolamento de produção e certificações não definidos |
| Responsável da etapa | Senhor Frio; execução individual, sem alegação de delegação |

Leia [PLANO.md](PLANO.md) e [FLUXO.md](FLUXO.md). Registrar fatos observados, revisão, falhas e próxima ação. Histórico anterior permanece no Git.
