import os
from pathlib import Path

import pytest

import pytest
import pytest_html
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions


def pytest_addoption(parser):
    """Registra as opções --headless e --browser na linha de comando do Pytest."""
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Executa o navegador sem abrir a janela",
    )
    parser.addoption(
        "--browser",
        action="store",
        default="chrome",
        choices=["chrome", "edge", "firefox"],
        help="Navegador usado nos testes (padrão: chrome)",
    )


def configurar_chromium(opcoes, headless):
    """Aplica as configurações comuns ao Chrome e ao Edge (ambos usam Chromium)."""
    # Desliga o gerenciador de senhas e o aviso de senha vazada, que abre
    # um popup e bloqueia a página após o login.
    opcoes.add_experimental_option(
        "prefs",
        {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        },
    )

    if headless:
        opcoes.add_argument("--headless=new")
        # Sem janela, o navegador usaria uma tela minúscula e esconderia elementos.
        opcoes.add_argument("--window-size=1920,1080")

    return opcoes


def criar_chrome(headless):
    """Cria o Chrome."""
    return webdriver.Chrome(options=configurar_chromium(ChromeOptions(), headless))


def criar_edge(headless):
    """Cria o Edge."""
    opcoes = configurar_chromium(EdgeOptions(), headless)

    # No CI (runner Linux descartável), o Edge fecha ao iniciar sem estas opções.
    # Não usar no computador local: --no-sandbox desliga uma proteção de segurança.
    if os.environ.get("CI"):
        opcoes.add_argument("--no-sandbox")
        opcoes.add_argument("--disable-dev-shm-usage")

    return webdriver.Edge(options=opcoes)


def criar_firefox(headless):
    """Cria o Firefox."""
    opcoes = FirefoxOptions()

    if headless:
        opcoes.add_argument("-headless")
        # Mesmo motivo do Chromium: sem janela, o tamanho padrão é pequeno.
        opcoes.add_argument("--width=1920")
        opcoes.add_argument("--height=1080")

    return webdriver.Firefox(options=opcoes)


CRIADORES = {
    "chrome": criar_chrome,
    "edge": criar_edge,
    "firefox": criar_firefox,
}


@pytest.fixture
def driver(request):
    """Abre o navegador escolhido para cada teste e o fecha no final."""
    headless = request.config.getoption("--headless")
    navegador = request.config.getoption("--browser")

    d = CRIADORES[navegador](headless)

    if not headless:
        d.maximize_window()

    yield d
    d.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Quando um teste falha, tira um screenshot e o anexa ao relatório HTML."""
    outcome = yield
    relatorio = outcome.get_result()

    # Só age na execução do teste ("call") e apenas se ele falhou.
    if relatorio.when == "call" and relatorio.failed:
        driver = item.funcargs.get("driver")
        if driver is None:
            return  # teste que não usa navegador

        # 1) Foto anexada ao relatório HTML
        imagem_base64 = driver.get_screenshot_as_base64()
        extras = getattr(relatorio, "extras", [])
        extras.append(pytest_html.extras.png(imagem_base64))
        relatorio.extras = extras

        # 2) Foto salva como arquivo em reports/screenshots/
        pasta = Path("reports") / "screenshots"
        pasta.mkdir(parents=True, exist_ok=True)
        # Os colchetes do nome do teste parametrizado não são bons em nome de arquivo.
        nome_arquivo = item.name.replace("[", "_").replace("]", "")
        driver.save_screenshot(str(pasta / f"{nome_arquivo}.png"))
