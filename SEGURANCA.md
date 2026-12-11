# Segurança do Mark-AI

## Escopo e estado

Em 11 de dezembro de 2026, o responsável pelo projeto aprovou o plano da revisão `a99fb2e`. Este documento define os controles para a ferramenta local de matemática criptográfica e para uma futura API nos EUA. O repositório contém planejamento e três exercícios. A implementação, os testes operacionais e a decisão de lançamento estão pendentes. Registre a versão testada, a data, o ambiente e o resultado de cada controle antes de promover uma versão.

## Dados e fronteiras de confiança

No modo local, a aplicação recebe o enunciado, valida formato e tamanho, executa a inferência, confere a operação matemática quando houver verificador e devolve a resposta. Na API, um serviço autenticado aplica autorização e cotas antes de encaminhar o pedido ao processo de inferência. O processo precisa do enunciado em claro durante o cálculo. Discos e canais cifrados protegem outras etapas desse percurso.

| Ativo | Exposição a controlar | Tratamento proposto |
| --- | --- | --- |
| Enunciados, respostas e resultados intermediários | Logs, caches, telemetria, mensagens de erro e mistura de sessões | Processar em memória por padrão. Descartar ao encerrar a requisição. Desabilitar captura de conteúdo em todas as camadas e dumps do processo em produção. |
| Chaves privadas e credenciais operacionais | Inclusão em prompts ou acesso pelo modelo | Usar parâmetros públicos ou fictícios nos exercícios. Manter credenciais do serviço em um gerenciador de segredos fora do contexto do modelo. |
| Exemplos de avaliação e treino | Incorporação involuntária de dados de usuários ou dos gabaritos no prompt | Versionar origem e autorização dos dados. Enviar ao modelo somente o campo `input`. Usar conversas para treinamento apenas mediante decisão específica de coleta e consentimento aplicável. |
| Pesos, adaptadores e dependências | Alteração de artefatos entre avaliação e implantação | Fixar revisão e hashes em manifesto confiável. Verificar antes do carregamento, preferir pesos em safetensors e revisar código customizado antes de habilitá-lo. |
| Metadados operacionais e backups | Acesso indevido ou retenção excessiva | Registrar ID de requisição, versão, latência, contagens, categoria de erro e decisão do verificador. Proposta inicial de retenção de 30 dias para telemetria operacional. Documentar expiração de backups e trilha administrativa separadamente. |

## Perfil criptográfico

| Uso | Parâmetro aprovado | Como verificar |
| --- | --- | --- |
| Conexões de rede | TLS 1.3 para a API e para conexões entre serviços em máquinas distintas. Usar biblioteca mantida, validação de cadeia e nome do certificado, renovação automática e alerta de expiração. Suítes de referência TLS_AES_128_GCM_SHA256 e TLS_AES_256_GCM_SHA384. | Conferir protocolo negociado no ambiente de homologação. Conexões com certificado inválido ou protocolo abaixo da política devem falhar. |
| Armazenamento | Habilitar criptografia gerenciada em volumes, objetos, snapshots e backups. Para objetos que precisem de cifra na aplicação, usar AES-256-GCM por biblioteca de alto nível, nonce de 96 bits único por chave e tag de 128 bits. Delegar a geração de chaves e o controle de nonces ao mecanismo de criptografia gerenciada quando disponível. | Inventariar recursos, recuperar backup de teste e verificar que conteúdo ou tag alterados são rejeitados antes de liberar texto claro. |
| Gestão de chaves | Usar criptografia de envelope. O KMS protege as chaves de dados. Separar ambientes, limitar identidades autorizadas a decifrar e auditar o uso. Usar gerador criptográfico do sistema para material aleatório. Após suspeita de exposição, revogar acesso e avaliar a recifragem dos dados afetados. | Testar negação entre ambientes, rotação e restauração de um backup anterior. Manter versões antigas acessíveis apenas pelo período necessário para recuperar dados autorizados. |
| Identidade | Usar provedor de identidade via OIDC, MFA para administradores e credenciais de curta duração para serviços. Na API, validar assinatura, emissor, audiência e expiração do token e autorizar o acesso ao recurso em cada requisição. | Testar token expirado, audiência incorreta, acesso entre dois usuários de teste e revogação administrativa. |

TLS protege o trajeto até o serviço que termina a conexão. No modo por API externa, o provedor recebe o conteúdo enviado. Manter inferência local por padrão e habilitar o envio externo apenas para dados autorizados após verificar retenção, uso para treino e condições do provedor. A indisponibilidade da GPU local deve produzir um erro explícito em vez de acionar envio externo automático.

## Controles específicos de IA

1. **Permissões.** Tratar texto do usuário e saída do modelo como dados. Executar a inferência sob identidade sem privilégios administrativos, com pesos somente para leitura, diretório temporário por execução e saída de rede bloqueada no processo local. Autorizar operações no código da aplicação.
2. **Ferramentas matemáticas.** Expor operações predefinidas com argumentos inteiros tipados, limites de tamanho e prazo de execução. Evitar avaliação dinâmica de expressões como código. Renderizar a resposta como texto ou Markdown sanitizado.
3. **Exatidão.** Para cada operação suportada, conferir o resultado com aritmética exata ou biblioteca revisada. Usar vetores de teste independentes na avaliação. Marcar como verificado somente o resultado que passou na conferência. Em caso de divergência ou operação sem suporte, comunicar a limitação em inglês dos EUA.
4. **Disponibilidade e custo.** Configurar limites para bytes de entrada, bits dos operandos, tokens de entrada e saída, fila, concorrência por usuário e tempo total. Aplicar os limites também ao modo de raciocínio. Medir no hardware escolhido antes de fixar valores de produção. Ao cancelar ou exceder o prazo, liberar a tarefa e a memória associada.
5. **Separação de sessões.** Associar resultados e caches ao usuário autenticado. Desabilitar caches de respostas compartilhados por padrão. Restringir serviços de inferência ao processo local ou à rede privada.
6. **Versões.** Aplicar os mesmos testes ao Nemotron com raciocínio ligado e desligado, ao Qwen e a qualquer adaptador LoRA antes de torná-los disponíveis. Registrar revisão, dependências e configuração de geração para permitir reversão.

## Evidências para liberar o piloto

| Etapa | Responsável | Evidência esperada |
| --- | --- | --- |
| Definir o fluxo de dados | Lex Luthor | Inventário com finalidade, destino, retenção e responsável por exclusão. Identificar quais controles se aplicam ao CLI local e quais dependem da API. |
| Preparar a inferência local | Brainiac | Manifesto dos pesos e dependências. Demonstrar que uma revisão divergente é rejeitada, que o processo não requer segredos e que dados ficam locais durante a inferência. |
| Avaliar respostas e isolamento | Charada | Gabaritos independentes, casos inéditos e testes com marcadores fictícios. Conferir que um resultado incorreto perde o estado de verificado e que os marcadores de uma sessão ficam ausentes nas respostas de outra e nos logs. |
| Validar API e persistência quando habilitadas | Senhor Frio | Resultados dos testes de TLS, autorização por recurso, cotas, expiração de dados, rotação de chaves e restauração. Medir latência, memória e liberação de recursos após cancelamento. |
| Decidir publicação | Lex Luthor | Vincular evidências à revisão candidata. Registrar lacunas, responsáveis e decisão. Bloquear publicação do recurso afetado em caso de exposição de conteúdo, falha de autorização ou aceitação de artefato adulterado. |

## Resposta a incidentes

Senhor Frio isola o componente afetado, suspende a integração ou versão e revoga credenciais expostas. Brainiac identifica as revisões envolvidas e recupera a última versão verificada. Charada reproduz a falha com dados fictícios e testa a correção. Lex Luthor registra o período, os dados possivelmente afetados e os responsáveis pela comunicação aplicável. Preservar evidências com acesso restrito e reabrir o serviço após validar o controle que falhou.

## Referências

- [TLS 1.3 — RFC 8446](https://www.rfc-editor.org/rfc/rfc8446)
- [NIST SP 800-38D — Galois/Counter Mode](https://csrc.nist.gov/pubs/sp/800/38/d/final)
- [NIST SP 800-57 Parte 1 — Gestão de chaves](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final)
- [OWASP — Segurança de aplicações com modelos de linguagem](https://genai.owasp.org/)
