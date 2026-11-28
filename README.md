# Leitor Inteligente de Documentos

**Integrantes:**
- Gustavo Caiuã Martins Mendes
- Maria Fernanda Bicalho Veloso
- Anne Karoline Pacheco Veloso
- Ruan Christian
- Gustavo Peixoto

**Disciplina:** Computação Gráfica  
**Professor:** Pedro Cândido

Sistema de reconhecimento óptico de caracteres (OCR) desenvolvido em Python, utilizando técnicas de processamento digital de imagens, OpenCV e PaddleOCR para detectar regiões textuais e extrair textos de documentos a partir de imagens.

## 1. Sobre o projeto

O Leitor Inteligente de Documentos tem como objetivo facilitar a leitura e a extração de textos presentes em documentos digitalizados ou fotografados.

A aplicação recebe uma imagem, permite realizar ajustes de processamento e executa o reconhecimento de texto por meio de um modelo OCR. Os resultados são apresentados visualmente, permitindo comparar a imagem original, as etapas de preparação e as regiões identificadas pelo modelo.

## 2. Tecnologias utilizadas

- Python 3.12.10
- Streamlit 1.67.0
- OpenCV Contrib 4.10.0.84
- NumPy 2.3.5
- Pillow 12.1.0
- PaddleOCR 3.7.0
- PaddlePaddle 3.2.0

## 3. Funcionalidades

- Carregamento de imagens para análise.
- Seleção de imagens de demonstração.
- Pré-processamento de imagens.
- Conversão para escala de cinza.
- Redução de ruídos com filtro Gaussiano.
- Binarização adaptativa.
- Recorte de regiões da imagem.
- Ajustes opcionais de contraste com CLAHE.
- Opção de correção de perspectiva.
- Detecção de regiões que contêm texto.
- Reconhecimento de caracteres por OCR.
- Visualização das regiões detectadas e reconhecidas.
- Exibição de informações de confiança e desempenho.
- Avaliação textual por meio de métricas CER e WER, quando há texto de referência disponível.

## 4. Pré-processamento

O projeto utiliza diferentes operações para preparar as imagens:

**Escala de cinza:** converte a imagem para um único canal de intensidade, simplificando etapas posteriores.

**Filtro Gaussiano:** reduz ruídos e pequenas variações que podem interferir na análise.

**Binarização adaptativa:** separa regiões claras e escuras, destacando possíveis caracteres.

**CLAHE:** permite melhorar localmente o contraste da imagem.

**Recorte:** permite delimitar a região de interesse, reduzindo áreas desnecessárias para a análise.

**Correção de perspectiva:** recurso opcional para tentar corrigir distorções geométricas em documentos.

## 5. Reconhecimento de texto

O reconhecimento é realizado com PaddleOCR, utilizando o modelo configurado para o idioma português.

O processamento possui duas etapas principais:

1. Detecção: identificação das regiões que podem conter texto.
2. Reconhecimento: interpretação dos caracteres presentes nas regiões detectadas.

A aplicação apresenta visualmente essas informações, utilizando marcações coloridas para facilitar a análise dos resultados.

## 6. Métricas

O sistema possui funções para avaliação textual por meio de:

- CER (Character Error Rate): taxa de erro por caractere.
- WER (Word Error Rate): taxa de erro por palavra.
- Tempo de processamento: tempo utilizado na execução da análise.

As métricas CER e WER dependem da comparação entre o texto reconhecido e um texto de referência.

## 7. Estrutura do projeto

```text
LEITOR_INTELIGENTE_DOCUMENTOS/
│
├── app.py
├── README.md
├── requirements.txt
│
├── src/
│   ├── __init__.py
│   ├── preprocessing.py
│   ├── ocr_engine.py
│   ├── visualization.py
│   └── metrics.py
│
├── assets/
├── data_samples/
└── tests/
```

## 8. Instalação

É recomendado utilizar Python 3.12.

Crie um ambiente virtual:

```bash
python -m venv .venv
```

Ative o ambiente virtual no Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instale o PaddlePaddle para CPU:

```bash
python -m pip install paddlepaddle==3.2.0 -i https://www.paddlepaddle.org.cn/packages/stable/cpu/
```

Instale as demais dependências:

```bash
python -m pip install -r requirements.txt
```

## 9. Execução

Na pasta principal do projeto, execute:

```bash
python -m streamlit run app.py
```

A aplicação será aberta no navegador, permitindo selecionar uma imagem, configurar os parâmetros disponíveis e executar o reconhecimento.

Na primeira execução, o PaddleOCR poderá baixar automaticamente os arquivos dos modelos necessários. Por isso, é necessária conexão com a internet nessa etapa.

## 10. Testes e limitações

O sistema foi testado com imagens de documentos em diferentes condições de captura, incluindo páginas com inclinação, curvatura, iluminação irregular e diferenças de enquadramento.

Os testes demonstraram que o sistema consegue reconhecer textos mesmo em imagens com condições visuais desfavoráveis. Entretanto, os resultados variam conforme as características da imagem.

Em determinados documentos, algumas linhas, principalmente em regiões específicas da página, podem não ser detectadas. Essa limitação está relacionada à etapa de detecção de texto do modelo OCR.

Durante o desenvolvimento foram realizados experimentos com diferentes parâmetros de detecção, recortes, processamento de contraste, correção de perspectiva e estratégias alternativas de análise.

As alterações foram comparadas e algumas foram descartadas por não apresentarem melhoria consistente ou por prejudicarem o resultado geral.

As limitações identificadas são apresentadas como parte da avaliação técnica do projeto.

## 11. Créditos e uso de inteligência artificial

O projeto utiliza as seguintes tecnologias externas:

- PaddleOCR: modelo e biblioteca de reconhecimento óptico de caracteres.
- PaddlePaddle: estrutura de execução dos modelos.
- OpenCV: processamento de imagens.
- Streamlit: construção da interface interativa.
- NumPy e Pillow: manipulação de dados e imagens.

O ChatGPT foi utilizado como ferramenta de apoio durante o desenvolvimento, especialmente para pesquisa, organização, depuração, análise de problemas, revisão de código e documentação.

As sugestões foram avaliadas e testadas durante o desenvolvimento. As decisões finais de implementação e os resultados foram verificados por meio da execução da aplicação.

O sistema utiliza OCR como técnica de visão computacional e não integra um modelo VLM.

## 12. Considerações finais

O Leitor Inteligente de Documentos demonstra a aplicação de técnicas de processamento digital de imagens e reconhecimento óptico de caracteres em uma interface interativa.

O desenvolvimento envolveu implementação, testes, ajustes de parâmetros e análise de limitações, resultando em uma ferramenta funcional para leitura automatizada de documentos por meio de imagens.
