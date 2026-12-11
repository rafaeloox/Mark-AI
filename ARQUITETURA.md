# Proposta de arquitetura do Mark-AI

A primeira tarefa é resolver em inglês dos EUA problemas matemáticos de criptografia da internet. Os [casos de desenvolvimento](evaluation/cryptography.jsonl) incluem aritmética modular, curvas elípticas e expansão de chaves. A seleção do modelo depende do exemplo de uso da fase 1 do [plano](PLANO.md). Se a entrada principal for áudio, imagem ou uma tabela para previsão numérica, Brainiac deve rever essa hipótese.

## Decisões para o protótipo

Para geração de texto em inglês dos EUA, começar pelo NVIDIA Nemotron Nano 9B v2 pré-treinado em Linux com NVIDIA CUDA, PyTorch e Transformers. Avaliar o mesmo lote de exemplos com raciocínio ligado e desligado e usar Qwen2.5-7B-Instruct como referência local. Medir cada configuração separadamente, com um modelo por execução. Se a equipe dispuser de uma GPU AMD compatível, validar o caminho ROCm descrito abaixo. O GPT-4.1 mini é uma comparação opcional por API quando houver acesso, orçamento e permissão para enviar os exemplos.

A escolha para o piloto depende da avaliação da fase 2. Usar PEFT com LoRA somente se os erros observados justificarem ajuste fino. Executar os experimentos em blocos conforme o [fluxo por janela](FLUXO.md).

## Estrutura neural

O Qwen de referência usa um Transformer autorregressivo pré-treinado. O tokenizador divide a entrada em tokens. Uma camada de embeddings converte cada token em um vetor. Em cada bloco, a atenção causal combina informações dos tokens anteriores e do token atual, e uma rede feed-forward transforma essa representação. A camada de saída calcula os escores do próximo token. A geração repete esse processo até o encerramento da resposta ou o limite configurado.

O NVIDIA Nemotron Nano 9B v2 também gera texto de forma autorregressiva e combina camadas Mamba-2, redes feed-forward e quatro camadas de atenção. Cada modelo usa a arquitetura publicada pelo fornecedor. Quantidade de camadas, dimensão dos vetores e número de cabeças de atenção vêm da configuração da revisão escolhida. Os quatro agentes da equipe são papéis de desenvolvimento. O protótipo precisa de apenas um modelo gerador por execução.

## Modelos candidatos e ferramentas

| Caminho | Candidato | Como experimentar |
| --- | --- | --- |
| Local com raciocínio configurável | NVIDIA Nemotron Nano 9B v2 | Avaliar os modos de raciocínio ligado e desligado nas mesmas tarefas em inglês dos EUA. Pontuar a resposta final e medir tokens gerados, latência e pico de memória em cada modo. [Ficha oficial da NVIDIA](https://huggingface.co/nvidia/NVIDIA-Nemotron-Nano-9B-v2) |
| Local de referência | Qwen2.5-7B-Instruct | Usar Python, PyTorch e Hugging Face Transformers. Fixar a revisão do modelo e medir pico de memória e latência no equipamento disponível. Se usar quantização, registrar a precisão e avaliar a qualidade nessa configuração. [Ficha do modelo](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) |
| API | GPT-4.1 mini | Usar o SDK Python da OpenAI se o modelo estiver disponível na conta, houver orçamento e os dados puderem ser enviados ao provedor. Registrar o identificador da versão usada e o consumo por chamada. [Documentação do modelo](https://platform.openai.com/docs/models/gpt-4.1-mini) |

## Frameworks e infraestrutura de GPU

Para o primeiro protótipo com pesos locais, adotar Linux e uma GPU NVIDIA com a distribuição CUDA do PyTorch. Essa escolha concentra a validação inicial de Transformers e PEFT em uma única combinação de hardware e software. A configuração física depende do equipamento disponível e do orçamento. Na modalidade de API, o provedor executa o modelo e a aplicação cliente pode rodar em CPU.

Se houver uma GPU AMD disponível, verificar o modelo exato da placa, a distribuição Linux e a versão de PyTorch na matriz de compatibilidade do ROCm. Usar a distribuição ROCm do PyTorch e manter a mesma aplicação Python. Antes de adotar esse ambiente, executar a mesma avaliação de inferência usada como referência. Se houver ajuste fino, verificar também uma etapa de treinamento e o carregamento do adaptador salvo. [Compatibilidade do ROCm](https://rocm.docs.amd.com/en/latest/compatibility/compatibility-matrix.html)

Dimensionar a memória pela carga real. Com cerca de 7,6 bilhões de parâmetros, o Qwen ocupa aproximadamente 15,2 GB só em pesos de 16 bits. O contexto, o lote e as operações intermediárias também consomem memória. Medir a inferência com entradas do tamanho esperado e dimensionar o treino separadamente. Registrar GPU, VRAM, driver, versões das bibliotecas, precisão, pico de memória e tokens por segundo para reproduzir a decisão.

## Aplicação, avaliação e ajuste

Começar com um comando Python que receba texto, monte a instrução, chame o candidato selecionado e devolva a resposta. Reaproveitar o mesmo comando para avaliar exemplos em JSONL. Usar pytest para verificar o comportamento do código e uma rubrica em inglês dos EUA para pontuar a qualidade das respostas. Adicionar FastAPI quando a tarefa exigir acesso por outro aplicativo.

Comparar os candidatos nos mesmos exemplos, com igual limite de saída e as metas da fase 2. Registrar taxa de respostas aceitas, latência e custo por tarefa aceita, incluindo o custo de computação na execução local. Priorizar execução local se os dados precisarem permanecer na máquina. Entre opções viáveis que atingirem a qualidade e a latência desejadas, escolher a de menor custo medido.

Se os testes mostrarem erros recorrentes que exemplos supervisionados possam corrigir, usar PEFT com LoRA para um piloto no modelo local. O método mantém os pesos originais congelados e aprende matrizes pequenas de atualização. Comparar o adaptador com o mesmo modelo sem ajuste. Para erros causados por documentos ausentes ou desatualizados, experimentar primeiro recuperar os trechos relevantes e fornecê-los como contexto.

## Próxima decisão

Brainiac verifica hardware disponível, orçamento e restrições de envio de dados para confirmar a viabilidade do primeiro teste. Os experimentos seguem o [fluxo por janela](FLUXO.md).

## Segurança do piloto

Aplicar os [controles de dados, criptografia e inferência](SEGURANCA.md) ao caminho de execução escolhido.
