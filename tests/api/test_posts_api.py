import pytest

# Sempre defina um limite de tempo: sem ele, um servidor travado trava o teste.
TIMEOUT = 10
CAMPOS_POST = {"userId", "id", "title", "body"}


def test_listar_posts(api_url, sessao):
    """GET /posts retorna a lista completa, com os campos esperados."""
    resposta = sessao.get(f"{api_url}/posts", timeout=TIMEOUT)

    assert resposta.status_code == 200
    posts = resposta.json()
    assert len(posts) == 100
    assert CAMPOS_POST <= set(posts[0].keys())


@pytest.mark.parametrize("id_post", [1, 50, 100])
def test_buscar_post_existente(api_url, sessao, id_post):
    """GET /posts/{id} retorna o post pedido, em formato JSON."""
    resposta = sessao.get(f"{api_url}/posts/{id_post}", timeout=TIMEOUT)

    assert resposta.status_code == 200
    assert "application/json" in resposta.headers["Content-Type"]
    assert resposta.json()["id"] == id_post


def test_buscar_post_inexistente(api_url, sessao):
    """GET em um id que não existe retorna 404."""
    resposta = sessao.get(f"{api_url}/posts/9999", timeout=TIMEOUT)

    assert resposta.status_code == 404


def test_filtrar_posts_por_usuario(api_url, sessao):
    """GET /posts?userId=1 retorna só posts desse usuário."""
    resposta = sessao.get(f"{api_url}/posts", params={"userId": 1}, timeout=TIMEOUT)

    assert resposta.status_code == 200
    posts = resposta.json()
    assert len(posts) > 0
    assert all(post["userId"] == 1 for post in posts)


def test_comentarios_de_um_post(api_url, sessao):
    """GET /posts/1/comments retorna só comentários do post 1."""
    resposta = sessao.get(f"{api_url}/posts/1/comments", timeout=TIMEOUT)

    assert resposta.status_code == 200
    comentarios = resposta.json()
    assert len(comentarios) > 0
    assert all(comentario["postId"] == 1 for comentario in comentarios)


def test_criar_post(api_url, sessao):
    """POST /posts cria um post e devolve os dados enviados, com um id novo."""
    novo_post = {"title": "Post de teste", "body": "Conteudo do post", "userId": 1}

    resposta = sessao.post(f"{api_url}/posts", json=novo_post, timeout=TIMEOUT)

    assert resposta.status_code == 201
    criado = resposta.json()
    assert criado["title"] == novo_post["title"]
    assert "id" in criado


def test_atualizar_post(api_url, sessao):
    """PUT /posts/1 substitui o post e devolve os dados novos."""
    dados = {"id": 1, "title": "Titulo novo", "body": "Corpo novo", "userId": 1}

    resposta = sessao.put(f"{api_url}/posts/1", json=dados, timeout=TIMEOUT)

    assert resposta.status_code == 200
    assert resposta.json()["title"] == "Titulo novo"


def test_remover_post(api_url, sessao):
    """DELETE /posts/1 responde com sucesso."""
    resposta = sessao.delete(f"{api_url}/posts/1", timeout=TIMEOUT)

    assert resposta.status_code == 200