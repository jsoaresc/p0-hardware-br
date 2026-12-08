# p0-hardware-br
## Triador de PRUs - P0 - Primeiro Fluxo com LLM

Aplicação em Python que utiliza um modelo de linguagem LLM via interface programática para classificar textos de PRUs (*Product Reviews* / relatos de usuários) em **Qualitativa**, **Quantitativa** ou **Mista/Ambígua**, retornando uma justificativa curta, os elementos identificados e eventuais pontos de atenção.

> **Estado atual do projeto:** marco **Nível Básico (`p0-basico`)** — fluxo funcional mínimo em execução no ambiente Devel. Organização modular, tratamento avançado de erros, logs e testes automatizados serão adicionados nos marcos seguintes (`p0-intermediario` e `p0-avancado`).

---

## Problema escolhido

Uma pessoa que analisa PRUs, Postagens Relacionadas ao Uso, precisa classificar cada texto como qualitativo, quantitativo ou misto e extrair os elementos que sustentam essa classificação, porque atualmente a triagem manual gera retrabalho e interpretações inconsistentes em textos ambíguos.

## Público-alvo

Analistas de produto, equipes de atendimento/qualidade, pesquisadores ou estudantes que lidam com avaliações textuais de usuários e precisam separar percepções descritivas de dados mensuráveis.

## Por que utilizar um LLM

Regras fixas ou expressões regulares, regex, não resolvem o problema de forma confiável porque a classificação depende de interpretação semântica:
- Um texto pode conter números, como datas, códigos ou numeração de itens e ainda assim ser estritamente qualitativo.
- Um relato pode mencionar mensurações ou comparações de desempenho sem usar algarismos explícitos
---

## Funcionamento da solução

1. O usuário envia o texto de uma PRU pela interface web construída com **Gradio**.
2. A aplicação lê as configurações de acesso ao LLM a partir de variáveis de ambiente `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL` e `LLM_TIMEOUT`.
3. O código envia o texto combinado a um prompt de sistema para a API compatível com OpenAI do LLM configurado.
4. A resposta padronizada é exibida diretamente na tela, sem reaproveitar o histórico de conversas anteriores para evitar contaminação entre análises independentes.

---

## Limites do projeto

**Dentro do escopo:**
- Aplicação em Python empacotada em Docker para execução no portal Devel.
- Chamada programática a um único LLM.
- Entrada e saída exclusivamente textuais.
- Proteção de configurações sensíveis por variáveis de ambiente.

**Fora do escopo:**
- Banco de dados ou persistência de histórico.
- Autenticação de usuários.
- RAG, agentes autônomos ou múltiplos modelos.
- Treinamento ou ajuste fino (*fine-tuning*) de modelos.

---

## Requisitos e versões

- **Docker Desktop** com suporte a `--platform linux/amd64`
- **Python:** `3.12` via imagem base `python:3.12-slim`
- **Bibliotecas principais `requirements.txt`:**
  - `gradio==6.32.0`
  - `openai==3.50.0`

---

## Estrutura inicial do repositório

```text
.
├── app.py              # Interface Gradio e chamada ao LLM
├── Dockerfile          # Empacotamento da aplicação para o Devel
├── requirements.txt    # Dependências Python fixadas
├── .env.example        # Modelo de variáveis de ambiente (sem credenciais reais)
├── .gitignore          # Exclusão de arquivos locais, segredos e imagens .tar
└── README.md           # Documentação do projeto
