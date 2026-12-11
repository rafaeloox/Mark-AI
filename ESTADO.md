# Estado do Mark-AI

Atualize este arquivo no lugar ao encerrar uma etapa ou antes de pausar. Mantenha apenas o contexto necessário para a próxima sessão.

| Campo | Registro atual |
| --- | --- |
| Etapa | Protótipo local executável para matemática criptográfica |
| Família de modelos | [Plano e critérios por modelo](FAMILIA.md). Cinco geradores de mídia em CPU e Isaac como interface do núcleo matemático. |
| Situação | CLI implementado com três operações, consulta a modelo local e avaliação por correspondência exata |
| Responsável | Charada |
| Critério de aceite | Resposta em inglês dos EUA com resultado exato e método de conferência coerente |
| Concluído | Papéis da equipe e fluxo por janela documentados em [AGENTS.md](AGENTS.md) e [FLUXO.md](FLUXO.md) |
| Planejamento | [Fases de desenvolvimento e treinamento](PLANO.md) documentadas. Fases 2 e 3 em andamento. Rubrica de explicação e metas quantitativas ainda precisam de validação. |
| Arquitetura | [Decisões para o protótipo](ARQUITETURA.md#decisões-para-o-protótipo) consolidadas. Primeiro teste previsto com Nemotron. Escolha para o piloto pendente de medição. |
| Segurança | [Controles e evidências de aceite](SEGURANCA.md) aprovados em 11 de dezembro de 2026. Implementação e validação pendentes. |
| Melhoria contínua | Comparação pareada implementada. Testes com respostas simuladas cobrem ganhos, regressões e falhas persistentes. Primeiro experimento real pendente. |
| Experimento Popcorn | Nas sementes 0 a 99, 48 movimentos por semente, o retorno circular produziu 14 deslocamentos maiores que dois pixels. A reflexão produziu zero e foi adotada. |
| Evidência | [Instruções do protótipo](README.md), [casos de desenvolvimento](evaluation/cryptography.jsonl), [casos reservados](evaluation/heldout.jsonl) e [testes](test_mark.py) |
| Verificação pendente | Aritmética e integração testadas com servidor simulado. Medição de modelos reais e validação de segurança pendentes. |
| Cota disponível e renovação | Desconhecidas |
| Próxima ação | Avaliar clipping e descontinuidades sonoras de Pew e Neko em sementes reservadas. Em paralelo, quando houver servidor com pesos revisados, avaliar Nemotron e Qwen para Isaac. |
