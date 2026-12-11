# Plano de desenvolvimento da família Mark

## Decisões e estágio

Isaac é o modelo matemático solicitado. Para os demais nomes, a primeira distribuição de funções é uma decisão de protótipo. Cada gerador aprende frequências de transição entre símbolos dos seus exemplos sintéticos. A renderização transforma os símbolos em notas, cores ou movimento. Isso permite medir propriedades do arquivo e testar o produto em CPU antes de escolher conjuntos de dados ou arquiteturas neurais maiores.

| Modelo | O que validar agora | Próximo experimento | Como decidir se vale manter a mudança |
| --- | --- | --- | --- |
| Pew | WAV mono válido, sinal audível e duração de 0,6 s | Variar o envelope de volume e o decaimento de frequência em pares de efeitos com a mesma semente | Medir clipping e comparar a percepção de estalos no início e no fim |
| Neko | WAV mono válido com 12 notas e duração de 2,4 s | Comparar transições de uma e duas notas nas mesmas sementes | Medir repetição de sequências e pedir avaliação cega de coerência melódica |
| Lily | PNG RGB válido e mosaico com simetria horizontal e vertical | Variar o tamanho das células em uma paleta fixa | Medir simetria e diversidade de padrões e avaliar legibilidade em miniatura |
| Ravena | PNG RGB válido com paleta escura própria | Variar contraste mantendo a mesma distribuição de tons | Medir luminância e distinguir formas em miniaturas |
| Popcorn | Um MP4 decodificável de 48 quadros a 12 fps | Comparar movimento com retorno pela borda e movimento com reflexão | Medir saltos entre quadros e conferir continuidade nos limites da cena |
| Isaac | Igualdade com gabaritos independentes, rejeição de argumentos inválidos e paridade com os comandos existentes | Avaliar respostas do Nemotron nos dois modos e confrontar cálculos suportados com o núcleo exato | Registrar erros por caso e distinguir falha matemática de falha de formato |

## Ordem de trabalho

1. **Versão inicial em CPU.** Entregar comandos reproduzíveis, formatos documentados e testes de integração para os seis nomes. Separar defeitos do gerador de falhas de codificação, como ausência de FFmpeg.
2. **Avaliação da mídia.** Usar sementes fixas durante desenvolvimento e separar outras para validação final. Medir duração, diversidade, contraste e continuidade segundo a tarefa. Resultados de integridade do arquivo e preferência humana devem ser registrados separadamente.
3. **Evolução neural.** Escolher uma modalidade por vez com base nos erros observados. Para áudio, comparar uma representação mel-espectral com a síntese atual. Para imagens, avaliar uma base treinada com licença compatível. Para vídeo, medir coerência temporal entre quadros. Antes do treino, registrar origem e licença dos dados, separação por fonte, hardware, orçamento e critério de ganho.
4. **Integração do produto.** Medir latência, memória e tamanho dos arquivos antes de definir limites de serviço. Aplicar os [controles aprovados](SEGURANCA.md) a qualquer processador externo, peso ou dado novo. Manter a versão de referência disponível para reversão.

## Responsabilidade e retomada

Lex Luthor mantém a ordem dos experimentos. Brainiac formula a hipótese e escolhe o modelo de referência. Senhor Frio implementa a menor mudança comparável. Charada registra resultados e regressões no [estado do projeto](ESTADO.md). A cada sessão, partir da próxima ação registrada e avançar nas etapas independentes dos recursos indisponíveis.
