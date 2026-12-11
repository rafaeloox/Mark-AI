# Estado do Mark-AI

| Campo | Registro |
|---|---|
| Data | 11/12/2026 |
| Escopo aprovado | Sete Cats Models próprios, Flowers, Skills, cognição, treinamento, interoperabilidade, ciência, indústria e segurança |
| Cronograma | Desenvolvimento agora; treinamento previsto fim/2027; lançamento pretendido 2030 |
| Meta neural | 600 trilhões de pesos únicos treinados; objetivo expandido 1,8 quadrilhão; [ADR 0002](docs/adr/0002-neural-scale.md). Viabilidade física em escala não demonstrada. |
| Infraestrutura | CPU-first; investimento de escala adiado até capacidade financeira |
| Base anterior | Catálogo, permissões, tokenizer, decoder causal sintético de 2.736 parâmetros, manifestos de escala e integridade; inferência externa desativada |
| Trabalho desta revisão | Backend tensorial de referência, orçamento de trabalho por esforço, profiling, oráculo independente de um token, projeção final seletiva e requisitos de eficiência/qualidade. [Escopo](docs/architecture/EFFICIENCY.md) |
| Verificação | Python 3.13.5 CPU: python -m unittest discover -v; 41 testes aprovados, zero falhas/skips, 4.112 s. Fixture de 16 tokens: 46.992 para 15.792 unidades proxy, logits finais idênticos. Energia desconhecida. |
| Limitações | Zero pesos treinados; backend CPU não acelerado, métricas proxy, sem medição de energia/heap, KV cache, geração ou checkpoint loader; supervisor ainda cooperativo em processo confiável. |
| Próxima ação | KV cache e inferência incremental com paridade independente multi-token, amostragem limitada e checkpoint sintético; supervisor independente persistente antes de serviço. |
| Bloqueios futuros | Orçamento, hardware, corpus autorizado, métricas quantitativas de inteligência, medição de energia, isolamento de produção e certificações não definidos |
| Responsável da etapa | Senhor Frio; execução individual, sem alegação de delegação |

Leia [PLANO.md](PLANO.md) e [FLUXO.md](FLUXO.md). Registrar fatos observados, revisão, falhas e próxima ação. Histórico anterior permanece no Git.
