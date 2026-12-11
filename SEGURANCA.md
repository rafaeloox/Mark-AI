# Segurança do Mark-AI

Controles mandatórios para desenvolvimento, produção e laboratórios. A aprovação do planejamento não constitui evidência de implementação. Preserva o perfil criptográfico aprovado anteriormente e amplia o escopo.

## Fronteiras e dados
Negação por padrão; identidade por organização, usuário, agente, tarefa e serviço; autorização por recurso e operação no servidor. Inferência e execução isoladas, sem privilégios administrativos, pesos somente leitura, diretórios temporários, rede bloqueada por padrão e saída via gateway autorizado. Não expor segredos ao contexto neural; usar credenciais temporárias com escopo mínimo. Isolar sessões, arquivos, caches, memória, tenants e agentes; bloquear acesso transversal. Sem fallback para inferência externa. Fontes, prompts e saídas são dados não confiáveis; validar esquemas e sanitizar apresentação. Retenção de conteúdo desabilitada por padrão; telemetria sem prompts; política de retenção inicial de metadados de 30 dias sujeita a necessidade e lei, com expiração de backups.

## Perfil criptográfico
TLS 1.3 entre serviços e API com cadeia/nome/expiração verificados; suítes de referência TLS_AES_128_GCM_SHA256/TLS_AES_256_GCM_SHA384. Cifrar volumes, objetos e backups; quando necessário AES-256-GCM com nonce de 96 bits único por chave e tag de 128 bits via biblioteca revisada. Envelope encryption e KMS/HSM; rotação, revogação e segregação por ambiente. OIDC, MFA administrativo, tokens com assinatura, emissor, audiência e expiração; mTLS para serviços pertinentes. Usar aleatoriedade do sistema. Não criar primitivas proprietárias de produção. Ver [criptografia](docs/cybersecurity/CRYPTOGRAPHY.md).

## Política e ameaças
Classificar risco R0 mínimo, R1 baixo, R2 moderado, R3 elevado, R4 crítico, R5 proibido conforme ação/contexto; R5 sempre negado; R3/R4 exigem avaliação setorial, autorização e supervisão. Limites de tokens, tempo, entrada, operandos, filas, memória, custo e concorrência; cancelamento libera recursos. Verificar matemática exata por ferramenta independente. Proteger contra injeção de instruções, exfiltração, envenenamento, escalada, replicação, conluio, adulteração de pesos e dependências. Manifests assinados/hashes, dependências fixadas e revisão de código customizado. Sem alteração automática de pesos ou política.

## Evidência
Testar certificado inválido, token expirado, audiência errada, revogação, tentativas entre tenants, canários fictícios ausentes dos logs, artefato alterado, perda de rede, cancelamento, teto de custo e recuperação de backup. Testes adversariais autorizados em laboratório isolado. Bloquear promoção em falha de autorização, isolamento, integridade, Switch Off ou exposição. Charada verifica; Lex aprova; Senhor Frio isola, revoga e restaura; Brainiac investiga revisão e causa. Preservar evidências com acesso restrito e comunicar conforme obrigações.

## Referências
[RFC 8446](https://www.rfc-editor.org/rfc/rfc8446), [NIST SP 800-38D](https://csrc.nist.gov/pubs/sp/800/38/d/final), [NIST SP 800-57](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final), [OWASP GenAI](https://genai.owasp.org/). Ver [Constituição](CONSTITUTION.md), [Switch Off](docs/safety/SWITCH-OFF.md) e [gates](docs/evaluation/RELEASE-GATES.md).
