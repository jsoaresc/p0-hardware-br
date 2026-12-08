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
