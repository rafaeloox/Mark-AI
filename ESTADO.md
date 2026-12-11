# Estado do Mark-AI

| Campo | Registro |
|---|---|
| Data | 11/12/2026 |
| Escopo aprovado | Sete Cats Models próprios, Flowers, Skills, cognição, treinamento, interoperabilidade, ciência, indústria e segurança |
| Cronograma | Desenvolvimento agora; treinamento previsto fim/2027; lançamento pretendido 2030 |
| Infraestrutura | CPU-first; investimento de escala adiado até capacidade financeira |
| Código existente | CLI matemático exato, protótipos de mídia procedurais, avaliações e testes históricos |
| Legado | Inferência externa desativada; fixtures procedurais e matemática exata preservadas; testes comparativos usam mocks |
| Evidência histórica | Experimento Popcorn histórico: reflexão eliminou 14 saltos >2 pixels em 100 sementes comparadas |
| Trabalho desta revisão | Catálogo, política, tokenizer UTF-8, atenção causal CPU e cancelamento cooperativo implementados; [escopo e limitações](docs/architecture/CPU-FOUNDATION.md) |
| Verificação | Python 3.13.5, CPU local: python -m unittest discover -v; 18 testes passaram, zero falhas ou skips, 4.010 s. Todos os 14 arquivos de código/testes/fixtures comparados por hash com a árvore candidata. CLI de catálogo/tokenizer também executada. |
| Próxima ação | Integrar autorização e cancelamento no runtime; desenvolver configuração neural, embeddings, normalização, MLP, projeções e teste de bloco causal com tensores sintéticos; evoluir Switch Off para supervisor em processo independente e persistente |
| Bloqueios futuros | Orçamento, hardware, corpus autorizado, métricas quantitativas, isolamento de produção e certificações ainda não definidos |
| Responsável sugerido | Brainiac (contratos), Senhor Frio (implementação), Charada (validação), Lex (gate) |

Leia [PLANO.md](PLANO.md) e [FLUXO.md](FLUXO.md). Registrar apenas fatos observados, revisão testada, falhas, próxima ação. Histórico anterior permanece no Git.
