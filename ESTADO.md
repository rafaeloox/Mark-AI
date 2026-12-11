# Estado do Mark-AI

| Campo | Registro |
|---|---|
| Data | 11/12/2026 |
| Escopo aprovado | Sete Cats Models próprios, Flowers, Skills, cognição, treinamento, interoperabilidade, ciência, indústria e segurança |
| Cronograma | Desenvolvimento agora; treinamento previsto fim/2027; lançamento pretendido 2030 |
| Meta neural | 600 trilhões de pesos únicos treinados; objetivo expandido 1,8 quadrilhão; [ADR 0002](docs/adr/0002-neural-scale.md). Viabilidade física em escala não demonstrada. |
| Infraestrutura | CPU-first; investimento de escala adiado até capacidade financeira |
| Base anterior | Catálogo, permissões, tokenizer, decoder causal sintético de 2.736 parâmetros, manifestos de escala, backend tensorial, orçamento computacional, contratos de intenção e evidência; inferência externa desativada |
| Revisão anterior | Inicialização isolada e limites Linux no worker sintético. |
| Verificação anterior | Baseline desta etapa: 93 testes em 30,372 s; sem falhas. |
| Trabalho desta revisão | Interface administrativa local de parada via socket Unix, autenticação de UID pelo kernel, protocolo limitado e confirmação após persistência; [escopo e evidência](docs/safety/OPERATOR-CONTROL.md). |
| Verificação | Python 3.13.5 Linux CPU: 103 testes em 26,938 s; zero falhas/skips; compileall aprovado. Dez testes novos. Energia desconhecida. |
| Limitações | Zero pesos treinados; sem interpretação semântica treinada, aprovação autenticada, cache de produção, geração semântica, checkpoints de pesos treinados, aceleração GPU ou medição de energia/heap; parada cooperativa persistente local, com interface administrativa local autenticada por UID, sem serviço de execução com privilégio independente, MFA, liveness obrigatório, contenção de descendentes ou gates não contornáveis; protótipo encerra filho direto, integrado à nova entrada de amostragem; interfaces diretas permanecem restritas ao laboratório. Guard de imports estáticos, não uma fronteira de segurança. |
| Próxima ação | Serviço com privilégios separados, liveness obrigatório, contenção de descendentes e ciclo de vida limitado com recuperação; preparar contratos de treino e backends alternativos sem atualização de pesos. |
| Bloqueios futuros | Orçamento, hardware, corpus autorizado, métricas quantitativas de inteligência, medição de energia, isolamento de produção e certificações não definidos |
| Responsável da etapa | Senhor Frio; execução individual, sem alegação de delegação |

Leia [PLANO.md](PLANO.md) e [FLUXO.md](FLUXO.md). Registrar fatos observados, revisão, falhas e próxima ação. Histórico anterior permanece no Git.
