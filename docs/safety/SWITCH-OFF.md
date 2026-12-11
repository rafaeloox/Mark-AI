# Switch Off
Obrigatório desde a primeira etapa. Controle separado dos modelos e agentes; identidade administrativa independente, MFA, credenciais fora do contexto e política negada por padrão. Estados RUNNING/QUIESCING/STOPPED/FAULT; stop idempotente, persistente, propagado a filhos. Reinício manual autorizado, nunca automático após emergência. Falha do controlador ou perda de heartbeat impede novas ações de risco.
Escopos S1 tarefa, S2 Flower, S3 modelo, S4 ferramentas/conectores, S5 comunicação externa, S6 treinamento, S7 global. Cancelar filas, bloquear novas execuções, revogar leases/credenciais, interromper computação, preservar evidência mínima e liberar recursos. Implementação inicial em CPU: CancellationToken e supervisor independente; simular falha, concorrência e reinício antes de produção. Equipamentos físicos exigem parada segura independente, interlocks e controle certificado; não cortar energia cegamente. Nenhum modelo pode alterar o controlador. Aceite: interrupção sob carga, propagação, persistência, revogação, fail-closed, impossibilidade de reativação por agente e logs de auditoria.

Implementação atual: [controle persistente local](PERSISTENT-CONTROL.md). S1/S7 cooperativos com comando em processo separado; os demais requisitos de produção acima continuam pendentes.

[Supervisor de subprocesso](PROCESS-SUPERVISOR.md): interrupção forçada de filho direto e aceite transacional experimental; autenticação, contenção de descendentes e integração neural permanecem pendentes.

[Interface administrativa local](OPERATOR-CONTROL.md): valida identidade de conta Linux nos dois lados do socket e reutiliza a parada persistente. MFA, separação de privilégios e disponibilidade obrigatória permanecem pendentes.
