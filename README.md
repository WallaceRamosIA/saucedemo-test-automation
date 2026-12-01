# Saucedemo test automation

[![Testes automatizados](https://github.com/WallaceRamosIA/selenium-estudo/actions/workflows/teste.yml/badge.svg)](https://github.com/WallaceRamosIA/selenium-estudo/actions/workflows/teste.yml)

Projeto de automação de testes web com **Python, Selenium e Pytest**, usando o site de prática [SauceDemo](https://www.saucedemo.com), e testes de API com **requests**, usando o [JSONPlaceholder](https://jsonplaceholder.typicode.com).

## O que está coberto

- Login com sucesso e cenários inválidos (parametrizados)
- Adicionar produto ao carrinho e validar o carrinho
- Ordenação de produtos (dropdown)
- Checkout completo e validação de campos obrigatórios
- Page Object Model (POM)
- Execução headless, relatório HTML e screenshot automático em falhas
- Execução em múltiplos navegadores (Chrome, Edge e Firefox)
- Testes de API REST com `requests`: GET, POST, PUT, DELETE, filtros e códigos de status
- Execução automática no GitHub Actions (CI)

## Estrutura

```
pages/              # Page Objects (login, produtos, carrinho, checkout)
tests/              # Testes de tela (Selenium)
tests/api/          # Testes de API (requests), sem navegador
estudos/            # Primeiros exercícios com Selenium (anteriores ao Page Object Model)
.github/workflows/  # Pipeline de CI (GitHub Actions)
conftest.py         # Fixture do driver, opções --headless e --browser, screenshot em falhas
pytest.ini          # Configuração do Pytest
requirements.txt    # Dependências
```

## Como executar

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

pytest -v                              # tudo, com janela do navegador (Chrome)
pytest -v --headless                   # tudo, sem janela
pytest -v --browser edge               # roda no Edge
pytest -v --browser firefox            # roda no Firefox
pytest -v --headless --browser firefox # Firefox sem janela

pytest -v tests/api                    # só os testes de API (sem navegador)
pytest -v --ignore=tests/api           # só os testes de tela

pytest -v --html=reports/relatorio.html --self-contained-html   # relatório HTML
```

Os navegadores precisam estar instalados. O Selenium baixa os drivers sozinho.

## Integração contínua

A cada push na branch `main`, o GitHub Actions roda:

- os testes de tela em modo headless no **Chrome, no Edge e no Firefox**, em jobs paralelos;
- os testes de API em um job próprio, sem navegador.

O relatório HTML de cada job (e os screenshots, em caso de falha) fica disponível como artifact da execução.

## Observações

- **Popup de senha vazada:** o Chrome pode abrir um aviso de "senha encontrada em vazamento de dados" após o login (o SauceDemo usa uma senha pública de teste), e ele bloqueia a página. O `conftest.py` desliga esse aviso.
- **Edge no CI:** no runner Linux do GitHub, o Edge só inicia com `--no-sandbox` e `--disable-dev-shm-usage`. Essas opções são aplicadas apenas quando a variável `CI` existe, e nunca no computador local.
- **Condição de corrida:** os Page Objects esperam a navegação terminar (por exemplo, a URL mudar) antes de ler elementos, porque a mesma classe CSS existe em páginas diferentes.
- **API de terceiros:** os testes de API usam o JSONPlaceholder, um serviço público que ocasionalmente responde 502. Por isso as requisições são repetidas (até 3 vezes) nesses casos.