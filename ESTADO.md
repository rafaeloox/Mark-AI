# Estado do Mark-AI

| Campo | Registro |
|---|---|
| Data | 11/12/2026 |
| Escopo aprovado | Sete Cats Models próprios, Flowers, Skills, cognição, treinamento, interoperabilidade, ciência, indústria e segurança |
| Cronograma | Desenvolvimento agora; treinamento previsto fim/2027; lançamento pretendido 2030 |
| Meta neural | 600 trilhões de pesos únicos treinados; objetivo expandido 1,8 quadrilhão, agregado provisoriamente entre os sete modelos; [ADR 0002](docs/adr/0002-neural-scale.md). Nenhuma viabilidade em escala demonstrada. |
| Infraestrutura | CPU-first; investimento de escala adiado até capacidade financeira |
| Base anterior | Catálogo, permissões, tokenizer UTF-8, atenção causal e cancelamento cooperativo; CLI matemático e fixtures procedurais preservados; inferência externa desativada |
| Trabalho desta revisão | Decoder causal sintético com embeddings, Q/K/V multihead, RoPE, RMSNorm, SwiGLU, residuais e logits; runtime interno com política e cancelamento. [Escopo e evidência](docs/architecture/DECODER.md) |
| Verificação | Python 3.13.5 CPU: python -m unittest discover -v; 26 testes aprovados, zero falhas/skips, 3.692 s. Smoke: 2.736 parâmetros padrão, seis tokens para "Mark", logits 6 x 259. |
| Atualização estratégica | Documentação de escala adicionada; nenhuma alteração de código ou nova execução de testes nesta revisão documental. Os 26 testes acima pertencem à revisão anterior do decoder. |
| Limitações | Sem treino, geração, KV cache, checkpoint validado, backend acelerado ou serviço público. Runtime/supervisor cooperativos em processo confiável, sem isolamento de produção ou quotas. |
| Próxima ação | Contabilidade exata de parâmetros e manifests virtuais para 600T/1,8Q, contrato de backend tensorial, oráculo numérico independente, paridade incremental e checkpoint sintético; supervisor persistente independente antes de serviço. |
| Bloqueios futuros | Orçamento, hardware, corpus autorizado, métricas quantitativas, isolamento de produção e certificações ainda não definidos |
| Responsável sugerido | Brainiac (contratos), Senhor Frio (implementação), Charada (validação), Lex (gate) |

Leia [PLANO.md](PLANO.md) e [FLUXO.md](FLUXO.md). Registrar apenas fatos observados, revisão testada, falhas, próxima ação. Histórico anterior permanece no Git.
