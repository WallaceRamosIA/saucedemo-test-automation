import pytest
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

URL_BASE = "https://jsonplaceholder.typicode.com"


@pytest.fixture
def api_url():
    """URL base da API de prática (JSONPlaceholder)."""
    return URL_BASE


@pytest.fixture
def sessao():
    """Sessão HTTP que repete a requisição quando o servidor devolve 502, 503 ou 504."""
    # O serviço de prática é de terceiros e às vezes responde 502 de forma passageira.
    repeticoes = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[502, 503, 504],
        raise_on_status=False,  # esgotadas as tentativas, devolve a última resposta
    )
    sessao = requests.Session()
    sessao.mount("https://", HTTPAdapter(max_retries=repeticoes))
    yield sessao
    sessao.close()