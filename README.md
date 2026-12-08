# Triador de PRUs — P0 (Primeiro Fluxo com LLM)

Aplicação em Python que utiliza um modelo de linguagem (LLM) por meio de sua interface programática para classificar textos de PRUs (*Product Reviews* / relatos de usuários sobre produtos) em **Qualitativa**, **Quantitativa** ou **Mista/Ambígua**, devolvendo justificativa curta, elementos identificados e eventuais pontos de atenção.

> **Estado atual do projeto:** marco **Nível Intermediário (`p0-intermediario`)** — arquitetura modularizada, contrato JSON validado, tratamento amigável de erros e suíte de testes simulados locais. Parâmetros configuráveis de geração, registros de execução (logs) sanitizados e validação em ambiente limpo serão concluídos no marco `p0-avancado`.

---

## Problema escolhido

Uma pessoa que analisa PRUs (avaliações e relatos de produtos) precisa classificar cada texto como qualitativo, quantitativo ou misto e extrair os elementos que sustentam essa classificação, porque atualmente a triagem manual gera retrabalho e interpretações inconsistentes em textos ambíguos.

## Público-alvo

Analistas de produto, equipes de qualidade/atendimento, pesquisadores ou estudantes que analisam avaliações textuais de usuários e precisam distinguir percepções subjetivas de informações mensuráveis.

## Por que utilizar um LLM

Regras fixas ou expressões regulares (regex) não resolvem o problema de maneira confiável porque a tarefa exige interpretação semântica:
- Um relato pode conter números (datas, códigos, numeração de itens) e ainda assim ser estritamente **qualitativo**.
- Um texto pode expressar medições, durações ou comparações de desempenho sem depender de padrões fixos de escrita, exigindo análise contextual para diferenciar opinião descritiva de dado mensurável.

---

## Arquitetura e funcionamento da solução

A aplicação foi organizada em módulos com responsabilidades separadas para evitar acoplamento entre interface, configuração, integração com o modelo e validação de saída:

```text
.
├── app.py                         # Camada de apresentação (Gradio): captura entrada e exibe saída/erros
├── src/
│   ├── __init__.py                # Inicialização do pacote
│   ├── config.py                  # Carregamento e validação de variáveis de ambiente
│   ├── errors.py                  # Exceções de domínio com mensagens amigáveis ao usuário
│   ├── prompt_builder.py          # Validação de entrada vazia e montagem da solicitação (contrato JSON)
│   ├── llm_client.py              # Adapter da API OpenAI e tradução de falhas de rede/autenticação
│   ├── response_parser.py         # Validação do JSON retornado pelo modelo e formatação em Markdown
│   └── service.py                 # Orquestração do fluxo com injeção de dependência
├── tests/
│   ├── __init__.py                # Inicialização da suíte de testes
│   ├── test_config_and_parser.py  # Testes simulados de configuração, entrada e parser JSON
│   └── test_service_and_errors.py # Testes simulados do serviço e erros da API (incl. credencial inválida)
├── Dockerfile                     # Empacotamento da aplicação para o portal Devel
├── requirements.txt               # Dependências Python fixadas
├── .env.example                   # Modelo de variáveis de ambiente (sem credenciais reais)
├── .gitignore                     # Exclusão de segredos, ambiente virtual, cache e arquivos .tar
└── README.md                      # Documentação do projeto
```

### Divisão das responsabilidades
1. **Captura da entrada e apresentação do resultado (`app.py`):** recebe o texto pela interface Gradio, aciona o serviço principal e exibe o parecer formatado ou a mensagem amigável de erro sem expor tracebacks técnicos.
2. **Carregamento da configuração (`src/config.py`):** lê e valida `LLM_BASE_URL` (incluindo prefixo `http://` ou `https://`), `LLM_API_KEY`, `LLM_MODEL`, `LLM_TIMEOUT` e `LLM_VERIFY_SSL`.
3. **Preparação da solicitação (`src/prompt_builder.py`):** bloqueia entradas vazias ou compostas apenas por espaços e monta as mensagens solicitando saída estruturada em JSON.
4. **Chamada ao modelo (`src/llm_client.py`):** isola o SDK `openai` e converte falhas técnicas (autenticação, timeout, conexão, modelo não encontrado `404`, erros `5xx`) em exceções de domínio controladas.
5. **Tratamento da resposta (`src/response_parser.py`):** valida a integridade do JSON retornado (removendo blocos ` ```json ` quando presentes), verifica os campos obrigatórios e formata o resultado final em Markdown.
6. **Orquestração (`src/service.py`):** conecta todas as etapas e permite injetar um cliente simulado nos testes locais.

### Erros tratados de forma controlada
- Entrada vazia ou apenas espaços em branco.
- Configuração ausente ou inválida (URL ausente, sem `http://`/`https://`, timeout inválido ou booleano inválido).
- Credencial ausente (`LLM_API_KEY` vazia ou não definida).
- Credencial inválida (`401`/`403` retornados pelo serviço).
- Indisponibilidade do LLM ou modelo não encontrado (`404`, `429`, `500`, `502`, `503`, `504`).
- Falha de comunicação com o endpoint.
- Tempo limite excedido (*timeout*).
- Resposta vazia, sem conteúdo utilizável ou fora do formato JSON esperado.

---

## Limites do projeto

**Dentro do escopo:**
- Aplicação Python empacotada em Docker para execução no portal Devel.
- Chamada programática a um único LLM compatível com a API OpenAI.
- Entrada e saída exclusivamente textuais.
- Proteção de credenciais e configurações por variáveis de ambiente.
- Tratamento de erros previsíveis, testes simulados e versionamento com branch e Pull Request.

**Fora do escopo:**
- Banco de dados ou persistência de histórico.
- Autenticação de usuários.
- RAG, agentes autônomos ou comparação entre múltiplos modelos.
- Treinamento ou ajuste fino (*fine-tuning*) de modelos.

---

## Requisitos e versões

- **Docker Desktop** (com suporte a `--platform linux/amd64`)
- **Python:** `3.12` (via imagem `python:3.12-slim`)
- **Bibliotecas principais (`requirements.txt`):**
  - `gradio==6.32.0`
  - `openai==3.50.0`

---

## Configuração de acesso ao LLM

Nenhuma credencial ou endereço privado permanece no código-fonte. O arquivo `.env.example` lista todas as variáveis esperadas:

```env
LLM_BASE_URL=https://endereco-da-llm:porta/v1
LLM_API_KEY=sua_chave_aqui
LLM_MODEL=qwen3.5:9b-q4_K_M
LLM_TIMEOUT=300
LLM_VERIFY_SSL=false
```

- **LLM institucional (portal Devel):** utilize o endereço interno e o modelo (`qwen3.5:9b-q4_K_M`) informados nas orientações do curso no Moodle. Mantenha `LLM_VERIFY_SSL=false` devido ao certificado autogerado do ambiente institucional. Como o serviço institucional não exige chave real, qualquer texto não vazio em `LLM_API_KEY` (ex.: `anything`) é aceito.
- **Outro provedor compatível com OpenAI (facultativo):** preencha `LLM_BASE_URL`, a `LLM_API_KEY` real do provedor, o `LLM_MODEL` correspondente e `LLM_VERIFY_SSL=true`. Eventuais custos e a proteção da chave ficam sob responsabilidade do usuário.

---

## Execução dos testes (reais vs. simulados)

Como o LLM institucional só é acessível a partir do Devel e não exige autenticação real por chave, a validação combina **testes reais** e **testes simulados**, claramente separados:

| Modalidade | Ambiente | Cenários validados |
| :--- | :--- | :--- |
| **Testes reais** | Portal Devel (interface Gradio conectada ao `qwen3.5:9b-q4_K_M`) | Classificação real de PRUs válidas (qualitativa, quantitativa e mista), bloqueio de entrada vazia na interface e resposta controlada diante de erro real de configuração/modelo (ex.: `LLM_MODEL` ou `LLM_BASE_URL` inválidos). |
| **Testes simulados** | Ambiente local ou container Docker via `unittest` (sem chamadas de rede) | Carregamento de configuração válida, URL ausente ou sem protocolo, timeout inválido, entrada vazia, **credencial ausente (`LLM_API_KEY`)**, **credencial inválida (`401` simulado)**, timeout, falha de conexão, indisponibilidade (`404`/`500`), resposta vazia e JSON inválido ou fora das categorias permitidas. |

### Rodar os testes simulados em ambiente virtual local

```bash
python3 -m venv .venv

# Linux / macOS:
source .venv/bin/activate

# Windows (PowerShell):
# .venv\Scripts\Activate.ps1

pip install -r requirements.txt
python -m unittest discover -s tests -t . -v
```

### Rodar os testes simulados usando a imagem Docker já construída

Substitua `nomeimagem` pelo nome usado no `docker build`:

```bash
docker run --rm -v "${PWD}/tests:/app/tests" --entrypoint python nomeimagem -m unittest discover -s tests -t . -v
```

*(No Windows com Prompt de Comando clássico, substitua `${PWD}` por `%cd%`.)*

---

## Exemplos de entrada e saída

### Exemplo 1 — PRU qualitativa (teste real no Devel)

**Entrada:**
> A bolsa térmica além de linda é super espaçosa. Produto de acordo com o anunciado e a entrega super rápida, entregou bem antes do prazo.

**Saída:**
- **Classificação:** Qualitativa
- **Justificativa:** O texto foca na descrição de atributos, percepções subjetivas e satisfação do cliente sem apresentar dados numéricos ou medições específicas.
- **Indicadores/Elementos identificados:** adjetivos (linda, espaçosa, rápida), expressão de conformidade (de acordo com o anunciado), referência temporal vaga (antes do prazo)
- **Ponto de atenção:** Nenhum

### Exemplo 2 — PRU mista (exemplo de referência)

**Entrada:**
> O fone tem acabamento excelente e é confortável, mas a bateria durou apenas 3 horas em vez das 8 horas prometidas.

**Saída esperada:**
- **Classificação:** Mista/Ambígua
- **Justificativa:** Combina avaliações subjetivas de conforto e acabamento com medições objetivas de autonomia da bateria.
- **Indicadores/Elementos identificados:** acabamento excelente, confortável, 3 horas de bateria, 8 horas prometidas
- **Ponto de atenção:** Nenhum

### Exemplo 3 — Entrada vazia (tratamento de erro)

**Entrada:**
> `   ` *(somente espaços)*

**Saída:**
> **Não foi possível concluir a triagem:** Entrada vazia: digite ou cole o texto de uma PRU antes de enviar.

---

## Limitações conhecidas (`p0-intermediario`)

- **Parâmetros de geração fixos:** temperatura e limite máximo de tokens ainda não são configuráveis por variáveis de ambiente (previsto para `p0-avancado`).
- **Ausência de logs estruturados:** a aplicação ainda não grava registros de execução padronizados para diagnóstico operacional (previsto para `p0-avancado`).
- **Adesão ao contrato JSON em modelos compactos:** modelos 9B quantizados podem eventualmente gerar JSON malformado ou fora das chaves exigidas; quando isso ocorre, o parser rejeita a saída e exibe uma mensagem clara orientando nova tentativa.

---

## Vídeo de demonstração

*Link do vídeo (YouTube — Não listado): será adicionado na entrega final (`p0-avancado`).*
