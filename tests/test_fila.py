import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture(autouse=True)
def limpar_estado():
    main.fila.clear()
    main.atendidos.clear()
    yield
    main.fila.clear()
    main.atendidos.clear()


@pytest.fixture
def client():
    return TestClient(main.app)


def entrar(client, nome, tipo):
    return client.post("/fila", json={"nome": nome, "tipo": tipo})


def nomes(client):
    return [c["nome"] for c in client.get("/fila").json()]


def test_fila_comeca_vazia(client):
    assert client.get("/fila").json() == []


def test_entrar_na_fila_retorna_201_e_posicao(client):
    r = entrar(client, "Ana", "N")
    assert r.status_code == 201
    assert r.json()["posicao"] == 1


def test_prioritario_passa_na_frente_dos_normais(client):
    entrar(client, "Ana", "N")
    entrar(client, "Bia", "N")
    entrar(client, "Caio", "P")
    assert nomes(client) == ["Caio", "Ana", "Bia"]


def test_prioritarios_mantem_ordem_de_chegada_entre_si(client):
    entrar(client, "Ana", "N")
    entrar(client, "Caio", "P")
    entrar(client, "Dani", "P")
    assert nomes(client) == ["Caio", "Dani", "Ana"]


def test_posicoes_sao_sequenciais(client):
    for n, t in [("Ana", "N"), ("Caio", "P"), ("Bia", "N")]:
        entrar(client, n, t)
    assert [c["posicao"] for c in client.get("/fila").json()] == [1, 2, 3]


def test_chamar_proximo_remove_o_primeiro_e_guarda_em_atendidos(client):
    entrar(client, "Ana", "N")
    entrar(client, "Bia", "N")
    r = client.put("/fila")
    assert "Ana" in r.json()["mensagem"]
    assert nomes(client) == ["Bia"]
    assert [c["posicao"] for c in client.get("/fila").json()] == [1]
    assert [c["nome"] for c in main.atendidos] == ["Ana"]


def test_chamar_proximo_com_fila_vazia(client):
    assert "ninguém" in client.put("/fila").json()["mensagem"]


def test_buscar_por_posicao(client):
    entrar(client, "Ana", "N")
    assert client.get("/fila/1").json()["nome"] == "Ana"


@pytest.mark.parametrize("posicao", [0, 2, 99, -1])
def test_buscar_posicao_inexistente_da_404(client, posicao):
    entrar(client, "Ana", "N")
    assert client.get(f"/fila/{posicao}").status_code == 404


def test_remover_cliente_reorganiza_posicoes(client):
    for n in ["Ana", "Bia", "Caio"]:
        entrar(client, n, "N")
    assert client.delete("/fila/2").status_code == 200
    assert nomes(client) == ["Ana", "Caio"]
    assert [c["posicao"] for c in client.get("/fila").json()] == [1, 2]


def test_remover_posicao_inexistente_da_404(client):
    assert client.delete("/fila/1").status_code == 404


@pytest.mark.parametrize(
    "corpo",
    [
        {"nome": "", "tipo": "N"},
        {"nome": "   ", "tipo": "N"},
        {"nome": "x" * 21, "tipo": "N"},
        {"nome": "Ana", "tipo": "X"},
        {"nome": "Ana", "tipo": "n"},
    ],
)
def test_entrada_invalida_da_422(client, corpo):
    assert client.post("/fila", json=corpo).status_code == 422
    assert client.get("/fila").json() == []


def test_nome_com_espacos_nas_pontas_e_limpo(client):
    assert entrar(client, "  Ana  ", "N").json()["nome"] == "Ana"
