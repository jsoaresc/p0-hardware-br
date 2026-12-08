# Triador de PRUs — P0

Aplicação em Python que utiliza um modelo de linguagem (LLM) via interface programática para classificar textos de PRUs (*Product Reviews* / relatos de usuários) em **Qualitativa**, **Quantitativa** ou **Mista/Ambígua**, retornando uma justificativa curta, os elementos identificados e eventuais pontos de atenção.

> **Estado atual do projeto:** marco **Nível Intermediário (`p0-intermediario`)** — arquitetura modularizada, contrato JSON validado, tratamento amigável de erros e testes simulados locais. Parâmetros configuráveis de geração, logs sanitizados e validação em ambiente limpo serão concluídos no marco `p0-avancado`.

---

## Problema escolhido

Uma pessoa que analisa PRUs (avaliações e relatos de produtos) precisa classificar cada texto como qualitativo, quantitativo ou misto e extrair os elementos que sustentam essa classificação, porque atualmente a triagem manual gera retrabalho e interpretações inconsistentes em textos ambíguos.

## Público-alvo

Analistas de produto, equipes de atendimento/qualidade, pesquisadores ou estudantes que lidam com avaliações textuais de usuários e precisam separar percepções descritivas de dados mensuráveis.

## Por que utilizar um LLM

Regras fixas ou expressões regulares (regex) não resolvem o problema de forma confiável porque a classificação depende de interpretação semântica:
- Um texto pode conter números (datas, códigos, numeração de itens) e ainda assim ser estritamente **qualitativo**.
- Um relato pode mencionar mensurações ou comparações de desempenho sem usar algarismos explícitos, exigindo leitura contextual para diferenciar percepção subjetiva de métrica objetiva.

---

## Arquitetura e funcionamento da solução

O fluxo foi dividido em módulos com responsabilidades separadas:

```text
.
├── app.py                        # Camada de apresentação (Gradio): captura entrada e exibe saída/erros
├── src/
│   ├── config.py                 # Carregamento e validação de variáveis de ambiente
│   ├── errors.py                 # Exceções de domínio com mensagens amigáveis
│   ├── prompt_builder.py         # Validação de entrada vazia e montagem do prompt (contrato JSON)
│   ├── llm_client.py             # Adapter da API OpenAI e tradução de erros de rede/autenticação
│   ├── response_parser.py        # Validação do JSON retornado e formatação em Markdown
│   └── service.py                # Orquestração do fluxo com injeção de dependência
├── tests/
│   ├── test_config_and_parser.py # Testes simulados de configuração, entrada e parser JSON
│   └── test_service_and_errors.py# Testes simulados do serviço e falhas da API (incl. credencial inválida)
├── Dockerfile                    # Empacotamento da aplicação para o Devel
├── requirements.txt              # Dependências Python fixadas
├── .env.example                  # Modelo de variáveis de ambiente (sem credenciais reais)
├── .gitignore                    # Exclusão de arquivos locais, segredos e imagens .tar
└── README.md                     # Documentação do projeto
