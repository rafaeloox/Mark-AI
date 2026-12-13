# Estado do Mark-AI

| Campo | Registro |
|---|---|
| Data | 11/12/2026 |
| Escopo aprovado | Sete Cats Models próprios, Flowers, Skills, cognição, treinamento, interoperabilidade, ciência, indústria e segurança |
| Cronograma | Desenvolvimento agora; treinamento previsto fim/2027; lançamento pretendido 2030 |
| Meta neural | 600 trilhões de pesos únicos treinados; objetivo expandido 1,8 quadrilhão; [ADR 0002](docs/adr/0002-neural-scale.md). Viabilidade física em escala não demonstrada. |
| Infraestrutura | CPU-first; investimento de escala adiado até capacidade financeira |
| Base anterior | Catálogo, permissões, tokenizer, decoder causal sintético de 2.736 parâmetros, manifestos de escala, backend tensorial, orçamento computacional, contratos de intenção e evidência; inferência externa desativada |
| Revisão anterior | Laboratório de gradientes completos com PyTorch e JAX (PR #22). |
| Verificação anterior | Baseline recuperada parcialmente: 13 testes de treinamento/gradientes aprovados em 5,524 s. |
| Trabalho desta revisão | Correção da perda saturada, objetivo em lote, junção tensorial de cabeças e contexto PyTorch; CI integral confirmada. [Escopo e evidência](docs/training/TRAINING.md). |
| Verificação | Python 3.13.5 Linux CPU: 138 testes em 31,190 s, zero falhas/skips; compileall e smoke tests aprovados; 66 hashes de código/testes/fixtures conferidos. Medianas históricas Torch 4,479→4,096 ms e JAX 305,700→221,766 ms; RSS JAX aumentou. Energia desconhecida. |
| Limitações | Zero pesos treinados; sem interpretação semântica treinada, aprovação autenticada, cache de produção, geração semântica, checkpoints de pesos treinados, aceleração GPU ou medição de energia/heap; parada cooperativa persistente local, com interface administrativa local autenticada por UID, sem serviço de execução com privilégio independente, MFA, lease contínuo/aceite atômico com liveness, contenção de descendentes ou gates não contornáveis; liveness por snapshots obrigatório na nova entrada supervisionada; protótipo encerra filho direto, integrado à nova entrada de amostragem; interfaces diretas permanecem restritas ao laboratório. Guard de imports estáticos, não uma fronteira de segurança. |
| Próxima ação | Orçamento explícito de backward/ativações e supervisão dos gradientes; ambiente reproduzível e investigação do aumento de memória JAX. Sem atualizar pesos; bloqueios de produção permanecem. |
| Bloqueios futuros | Orçamento, hardware, corpus autorizado, métricas quantitativas de inteligência, medição de energia, isolamento de produção e certificações não definidos |
| Responsável da etapa | Senhor Frio; execução individual, sem alegação de delegação |

Leia [PLANO.md](PLANO.md) e [FLUXO.md](FLUXO.md). Registrar fatos observados, revisão, falhas e próxima ação. Histórico anterior permanece no Git.

### Flowers · revisão visual provisória do Lotus

Hipótese verificada na branch feat/flowers-lotus: SVG e CSS nativos cobrem seis estados visuais interrompíveis em uma galeria isolada, sem dependência do núcleo. Manifesto, comparação e contrato em docs/flowers/gallery/. Chromium headless passou em 1280×800 e 390×844 com e sem movimento reduzido. O teste detectou uma falha de especificidade CSS, corrigida antes da repetição. Suíte da raiz: 138 testes, 7 ignorados, nenhum erro. Revisão de escopo: recursos locais, sem comandos operacionais ou serviços externos. Próxima ação: incorporar o original e o guia, verificar legibilidade em tamanho pequeno e solicitar revisão visual. Cota e renovação desconhecidas.

### Lotus · percurso por eventos

O redutor puro controla início, progresso, interrupção, saudação, falha, recuperação e retorno temporizado. Os controles de poses estão em uma área de revisão separada. A mesma instância SVG é preservada, com fonte local e digest SHA-256 conferido antes da importação. Testes do redutor e do percurso na interface cobrem teclado, foco visível, toque emulado, nome acessível e movimento reduzido. O Chromium passou em quatro configurações; a suíte da raiz continuou com 138 testes e 7 ignorados. WebKit do Playwright indisponível. Próxima etapa visual depende do novo desenho de Rafael.

### Lotus · estudo vetorial compacto

As referências Lotus-compacto.png e Lotus-poses.png orientaram um contorno único com três dobras fundidas. Vista clara/escura e legendas nas seis poses, a 32/48/160 px; testes de tamanho detectaram encolhimento no celular e passaram após ajuste. Quatro configurações Chromium aprovadas; redutor e suíte da raiz passaram (138 testes, 7 ignorados). HTML autônomo carregado sem rede em Chromium, com percurso início/falha/recuperação. Prévia autenticada na porta 3000. Safari físico e aprovação visual pendentes.

### Flowers · primeiro lote da galeria de elenco

Base preservada em 8d8b22b. As três pranchas originais orientaram seis estudos independentes de SVG e gesto: Lotus, Orchid, Sunflower, Rose, Magnolia e Camellia. A comparação com os PNGs finais e fichas de movimento individuais segue pendente. Outros 18 registros do catálogo aguardam arte. O Lotus coral permanece no histórico. Redutor Node passou; Chromium navegou nos 24 e exercitou os seis estados para cada rig em desktop e toque móvel emulado, incluindo recuperação e movimento reduzido. Export portátil dos seis testado sem subrecursos. Safari físico não verificado. Próxima ação: conferir cada handoff conforme chegar.

### Flowers · conferência do handoff 01

Seis SVGs comparados com os PNGs individuais, prova clara/escura e guia de gestos do Work. As diferenças e articulações estão registradas por personagem no README da galeria. O motor de estados foi preservado. O teste Chromium passou nas 12 combinações do lote: seis personagens em desktop/teclado e celular emulado/toque com movimento reduzido. A exportação portátil carregou os seis rigs sem subrecursos. Próxima conferência: aprovação visual de Rafael e integração independente dos seis handoffs do lote 02.

### Coleção aprovada · Flower 01–06

Base local limpa e remota conferida em 4a3e481. A galeria passou a usar exclusivamente os 24 IDs numerados da coleção aprovada. Seis SVGs articulados foram comparados aos PNGs originais em 32, 48 e 160 px nos fundos claro e escuro. Ajustada a cobertura entre os lóbulos de 06. Os gestos de execução seguem o guia Flowers-movimento-01-24. O redutor passou; Chromium passou nos seis estados dos seis rigs em desktop com teclado e celular emulado com toque e movimento reduzido (12 percursos). Conferida a navegação nos 24 IDs; 18 aguardam rig. Export HTML testado sem subrecursos. Aprovação das adaptações animadas e Safari físico pendentes.

### Coleção aprovada · Flower 07–12

Seis rigs próprios integrados com as cores do ZIP aprovado e articulações do guia de movimento. Comparação de repouso em dois fundos e 32/48/160 px. Chromium passou nos seis estados, interação, recuperação e movimento reduzido em 12 percursos nos seis novos IDs. Export portátil desta etapa testado. Total de rigs: 12/24. Aprovação visual das animações e Safari físico pendentes.

### Coleção aprovada · Flower 13–18

Seis rigs próprios integrados com as cores do ZIP aprovado e articulações do guia de movimento. Comparação de repouso em dois fundos e 32/48/160 px. Chromium passou nos seis estados, interação, recuperação e movimento reduzido em 12 percursos nos seis novos IDs. Export portátil desta etapa testado. Total de rigs: 18/24. Aprovação visual das animações e Safari físico pendentes.

### Coleção aprovada · Flower 19–24

Seis rigs próprios integrados com as cores do ZIP aprovado e articulações do guia de movimento. Comparação de repouso em dois fundos e 32/48/160 px. Chromium passou nos seis estados, interação, recuperação e movimento reduzido em 12 percursos nos seis novos IDs. Export portátil desta etapa testado. Total de rigs: 24/24. Aprovação visual das animações e Safari físico pendentes.

### Regressão geral · coleção 01–24

Revisão testada: 4e78732. Em docs/flowers/gallery, `node check_machine.mjs` e `python check_browser.py` terminaram com sucesso. Foram 48 percursos aprovados: cada ID de 01 a 24 em Chromium 1280×800 com teclado e 390×844 com toque emulado e movimento reduzido. A verificação percorreu os seis estados, erro/recuperação, repetição e cancelamento, foco visível, rótulo acessível, tamanhos reais e pose de execução estática. Os 24 SVGs têm digests distintos e dois caminhos de olhos por rig. Os olhos claros de 10 e 17 mantêm o contraste original; postura e legenda permanecem disponíveis. Export portátil de 179484 bytes, revisão 5 do mesmo arquivo da Library. Prévia autenticada responde em 3000. Safari em aparelho físico e aprovação visual dos movimentos continuam pendentes.

### Flowers · movimento contínuo dos 24 personagens · 13/12/2026

Base remota conferida em eb31fdf; nova branch feat/flowers-motion-24, sem merge.
Rafa forneceu os WEBPs individuais, prancha e LEIA-ME; este confirma que nomes
e animações ainda não estavam definidos. Mantidos os 24 rigs existentes e seus
digests. Animação nativa SVG/Web Animations, sem dependências: respiração,
piscadas, olhar limitado ao cursor, gestos por articulação nos seis estados,
pausa, movimento reduzido e suspensão fora da tela/aba oculta. Comparação com
Rive e limites registrados no README da galeria. Exportação de 24 SVGs
transparentes animados e HTML portátil de revisão. Nenhuma alteração no núcleo.

Verificação efetiva: sintaxe Node, redutor, 24 perfis com cancelamento, pausa,
visibilidade, mudança de preferência e limpeza; pins SHA-256, XML dos 24 SVGs
exportados e ausência de subrecursos no HTML aprovados. Suíte Python: 138
testes, 20 erros de permissão de socket, 7 skips. Inicialização do Chrome e
abertura de arquivo local no navegador de revisão bloqueadas pelo ambiente;
não foi feita nova validação visual em navegador. Download do logo original
também bloqueado por DNS; cabeçalho textual, sem símbolo substituto.
Próxima ação: abrir o HTML entregue em navegador e conferir os 24 movimentos,
desktop/toque e Safari, antes de aprovação visual ou merge. Cotas desconhecidas.

### Prova privada · expressão independente do estado

Base de integração cb9cff5. A pasta source do ZIP coincide com a galeria dessa revisão. O HTML do ZIP e o HTML avulso têm SHA-256 48e7d236dc076af21d5509945b55dcadc165e09e814caf50437acc396e7090e4 e contêm a revisão de movimento 9/20/34. Apenas os deltas de poses, amplitudes e tempos foram transportados. A chamada das articulações foi corrigida para passar iterações e atraso em seus parâmetros separados. Os SVGs de origem e o redutor permanecem íntegros.

O controle Expression altera olhos e postura em camadas independentes; Hold selected state permite comparar uma expressão no mesmo estado, inclusive conclusão. Sete expressões estáticas testadas nos IDs 03/10/20 em 48/160 px sobre dois fundos. O rosto claro de 10 dá contraste 1,59:1 com os olhos originais; legenda e postura continuam essenciais. Testes de estrutura e seis estados passaram em 24 rigs. Testes do redutor e ciclo de animação passaram; Chromium verificou keyframes 9/20/34 e continuidade da animação ao trocar expressão. Safari físico e aprovação perceptual de Rafael pendentes.
