# Proposta de arquitetura do Mark-AI

A hipótese inicial é uma tarefa de geração de texto em português. A seleção do modelo depende do exemplo de uso da fase 1 do [plano](PLANO.md). Se a entrada principal for áudio, imagem ou uma tabela para previsão numérica, Brainiac deve rever essa hipótese.

## Estrutura neural

Para o protótipo local, usar um Transformer autorregressivo pré-treinado. O tokenizador divide a entrada em tokens. Uma camada de embeddings converte cada token em um vetor. Em cada bloco, a atenção causal combina informações dos tokens anteriores e do token atual, e uma rede feed-forward transforma essa representação. A camada de saída calcula os escores do próximo token. A geração repete esse processo até o encerramento da resposta ou o limite configurado.

O candidato local usa a arquitetura publicada pelo fornecedor. Quantidade de camadas, dimensão dos vetores e número de cabeças de atenção vêm da configuração da revisão escolhida. Os quatro agentes da equipe são papéis de desenvolvimento. O protótipo precisa de apenas um modelo gerador por execução.

## Modelos candidatos e ferramentas

| Caminho | Candidato | Como experimentar |
| --- | --- | --- |
| Local | Qwen2.5-7B-Instruct | Usar Python, PyTorch e Hugging Face Transformers. Fixar a revisão do modelo e medir pico de memória e latência no equipamento disponível. Se usar quantização, registrar a precisão e avaliar a qualidade nessa configuração. [Ficha do modelo](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) |
| API | GPT-4.1 mini | Usar o SDK Python da OpenAI se o modelo estiver disponível na conta, houver orçamento e os dados puderem ser enviados ao provedor. Registrar o identificador da versão usada e o consumo por chamada. [Documentação do modelo](https://platform.openai.com/docs/models/gpt-4.1-mini) |

## Aplicação, avaliação e ajuste

Começar com um comando Python que receba texto, monte a instrução, chame o candidato selecionado e devolva a resposta. Reaproveitar o mesmo comando para avaliar exemplos em JSONL. Usar pytest para verificar o comportamento do código e uma rubrica em português para pontuar a qualidade das respostas. Adicionar FastAPI quando a tarefa exigir acesso por outro aplicativo.

Comparar os candidatos nos mesmos exemplos, com igual limite de saída e as metas da fase 2. Registrar taxa de respostas aceitas, latência e custo por tarefa aceita, incluindo o custo de computação na execução local. Priorizar execução local se os dados precisarem permanecer na máquina. Entre opções viáveis que atingirem a qualidade e a latência desejadas, escolher a de menor custo medido.

Se os testes mostrarem erros recorrentes que exemplos supervisionados possam corrigir, usar PEFT com LoRA para um piloto no modelo local. O método mantém os pesos originais congelados e aprende matrizes pequenas de atualização. Comparar o adaptador com o mesmo modelo sem ajuste. Para erros causados por documentos ausentes ou desatualizados, experimentar primeiro recuperar os trechos relevantes e fornecê-los como contexto.

## Próxima decisão

Lex Luthor registra uma entrada realista e a resposta esperada. Brainiac verifica hardware disponível, orçamento e restrições de envio de dados antes de escolher qual candidato medir primeiro. Os experimentos seguem o [fluxo por janela](FLUXO.md).
