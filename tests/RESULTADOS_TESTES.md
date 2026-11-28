# Leitor Inteligente de Documentos

**Integrantes:**
- Gustavo Caiuã Martins Mendes
- Maria Fernanda Bicalho Veloso
- Anne Karoline Pacheco Veloso
- Ruan Christian
- Gustavo Peixoto

**Disciplina:** Computação Gráfica  
**Professor:** Pedro Cândido

## 1. Objetivo

Este documento registra os testes realizados durante o desenvolvimento do Leitor Inteligente de Documentos, incluindo os resultados observados, os ajustes experimentados e as limitações identificadas.

Os testes foram realizados com imagens de páginas de livros e documentos, variando enquadramento, inclinação, curvatura e iluminação.

## 2. Ambiente utilizado

- Python: 3.12.10
- PaddleOCR: 3.7.0
- PaddlePaddle: 3.2.0
- OpenCV Contrib: 4.10.0.84
- Streamlit: 1.67.0
- NumPy: 2.3.5

## 3. Casos de teste

### Teste 01 — Página com enquadramento mais reto

**Condição da imagem:** página apresentada de maneira relativamente reta e com texto visualmente legível.

**Resultado observado:** o sistema detectou e reconheceu parte das linhas da página. Entretanto, algumas linhas da região superior não foram identificadas.

A comparação entre as marcações de detecção e reconhecimento mostrou que as duas etapas apresentaram praticamente a mesma área de cobertura. Isso indica que, nesse caso, a principal dificuldade ocorreu na detecção das regiões de texto.

**Conclusão:** funcionamento parcial, com perda de conteúdo na região superior da página.

### Teste 02 — Página inclinada, curvada e com iluminação irregular

**Condição da imagem:** página fotografada lateralmente, com curvatura e condições de iluminação desfavoráveis.

**Resultado observado:** o sistema apresentou bom resultado. As regiões de texto foram identificadas com marcações inclinadas, acompanhando a disposição das linhas na página. O reconhecimento textual também apresentou resultado satisfatório nos trechos detectados.

**Conclusão:** o sistema demonstrou capacidade de trabalhar com uma imagem visualmente mais complexa, embora isso não represente garantia de reconhecimento integral de qualquer documento.

### Teste 03 — Captura de tela do VS Code

**Condição da imagem:** captura de tela contendo código de configuração do PlatformIO e elementos da interface do Visual Studio Code.

**Resultado observado:** o sistema identificou 30 regiões, das quais 29 tiveram texto reconhecido e exibido. A confiança média foi de 99,27%.

**Métricas:** CER de 27,27% e WER de 47,67%, com tempo de processamento de 20,00 segundos.

**Conclusão:** o sistema conseguiu localizar e reconhecer a maior parte das regiões textuais, mas apresentou diferenças relevantes entre a confiança atribuída e a qualidade textual obtida na comparação com a referência.

## 4. Experimentos e ajustes realizados

Durante o desenvolvimento, foram realizadas diversas tentativas para melhorar a detecção e o reconhecimento.

| Experimento | Resultado observado |
|---|---|
| Ajustes nos parâmetros de detecção do PaddleOCR | Alteraram a cobertura das regiões identificadas. |
| `text_det_limit_side_len` configurado em 1280 | Apresentou resultados úteis para a detecção. |
| `text_det_limit_type` configurado como `min` | Melhorou a cobertura de determinadas regiões, mas não resolveu todas as falhas. |
| Redução de `text_det_thresh` para 0.1 | Proporcionou pequena melhora na identificação de algumas regiões. |
| Alteração de `text_det_box_thresh` | Foram avaliadas diferentes configurações. |
| Configurações mais agressivas de detecção | Produziram resultados menos precisos e regiões maiores ou inadequadas. |
| Processamento por múltiplas passagens | Produziu sobreposições e resultados textuais menos coerentes. |
| Divisão da imagem em faixas horizontais | Não apresentou melhoria consistente. |
| CLAHE para melhoria de contraste | Não proporcionou melhoria consistente nos testes realizados. |
| Recorte da região de interesse | Permitiu controlar melhor a área submetida à análise. |
| Correção de perspectiva | Foi implementada como recurso experimental, sem melhoria consistente que justificasse seu uso obrigatório. |

As configurações foram comparadas considerando a qualidade visual das detecções e a coerência dos textos reconhecidos.

## 5. Configuração mantida

Após os experimentos, foi mantida a seguinte configuração de detecção:

- `text_det_limit_side_len = 1280`
- `text_det_limit_type = "min"`
- `text_det_thresh = 0.1`
- `text_det_box_thresh = 0.5`

Essa configuração foi escolhida por apresentar um equilíbrio mais adequado entre os resultados observados nos testes.

## 6. Métricas de avaliação

O projeto contém funções para cálculo de:

- CER (Character Error Rate): taxa de erro por caractere.
- WER (Word Error Rate): taxa de erro por palavra.
- Tempo de processamento: duração da análise da imagem.

Os valores de CER e WER dependem de um texto de referência correspondente ao conteúdo da imagem. Os valores quantitativos devem ser registrados somente após a execução da avaliação com uma transcrição de referência conferida.

| Caso | CER | WER | Tempo de processamento |
|---|---:|---:|---:|
| Teste 01 — Página reta | 48,04% | 58,42% | 17,45 s |
| Teste 02 — Página inclinada e curvada | 18,85% | 16,67% | 11,44 s |
| Teste 03 — Captura de tela do VS Code | 27,27% | 47,67% | 20,00 s |

## 7. Limitações identificadas

Os testes demonstraram que o desempenho do sistema varia de acordo com as características da imagem e com as regiões de texto apresentadas.

Uma das limitações observadas foi a ausência de detecção de algumas linhas na região superior de uma das páginas analisadas.

Também foi observado que alterações nos parâmetros podem melhorar determinadas regiões e prejudicar outras. Por isso, nem todas as modificações experimentadas foram mantidas.

O sistema não garante a identificação de todo o texto em qualquer condição de captura.

## 8. Conclusão dos testes

Os testes demonstraram que a aplicação executa o processo de detecção e reconhecimento de texto em imagens com diferentes condições visuais.

Os experimentos realizados permitiram identificar limitações, comparar configurações e selecionar uma configuração final para o modelo.

Os resultados também evidenciaram que o reconhecimento óptico de caracteres depende não apenas da legibilidade visual do documento, mas da capacidade do detector de localizar corretamente as regiões que contêm texto.
