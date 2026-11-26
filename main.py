from datetime import datetime
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="API Fila de Atendimento")

clientes = []


class NovoCliente(BaseModel):
    nome: str = Field(min_length=1, max_length=20)
    tipo: Literal["N", "P"]


def fila_atual():
    fila = [c for c in clientes if not c["atendido"]]
    return sorted(fila, key=lambda c: c["posicao"])


def atualizar_posicoes(fila):
    for i, cliente in enumerate(fila, start=1):
        cliente["posicao"] = i


def mostrar(cliente):
    return {
        "posicao": cliente["posicao"],
        "nome": cliente["nome"],
        "tipo": cliente["tipo"],
        "data_chegada": cliente["data_chegada"],
    }


@app.get("/fila")
def listar_fila():
    return [mostrar(c) for c in fila_atual()]


@app.get("/fila/{id}")
def buscar_cliente(id: int):
    for cliente in fila_atual():
        if cliente["posicao"] == id:
            return mostrar(cliente)
    raise HTTPException(status_code=404, detail=f"Não existe ninguém na posição {id} da fila")


@app.post("/fila", status_code=201)
def entrar_na_fila(novo: NovoCliente):
    cliente = {
        "posicao": 0,
        "nome": novo.nome,
        "tipo": novo.tipo,
        "data_chegada": datetime.now(),
        "atendido": False,
    }
    fila = fila_atual()

    if novo.tipo == "P":
        indice = len([c for c in fila if c["tipo"] == "P"])
    else:
        indice = len(fila)

    fila.insert(indice, cliente)
    clientes.append(cliente)
    atualizar_posicoes(fila)

    return {**mostrar(cliente), "atendido": cliente["atendido"]}


@app.put("/fila")
def chamar_proximo():
    fila = fila_atual()
    if not fila:
        return {"mensagem": "Não há ninguém na fila"}

    chamado = fila[0]
    for cliente in fila:
        cliente["posicao"] -= 1
    chamado["atendido"] = True

    return {"mensagem": f"{chamado['nome']} foi chamado para o atendimento"}


@app.delete("/fila/{id}")
def remover_cliente(id: int):
    fila = fila_atual()
    for cliente in fila:
        if cliente["posicao"] == id:
            fila.remove(cliente)
            clientes.remove(cliente)
            atualizar_posicoes(fila)
            return {"mensagem": f"{cliente['nome']} foi removido da fila"}
    raise HTTPException(status_code=404, detail=f"Não existe ninguém na posição {id} da fila")
