from datetime import datetime

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="API Fila de Atendimento")

fila = []
atendidos = []


class NovoCliente(BaseModel):
    nome: str
    tipo: str


def atualizar_posicoes():
    posicao = 1
    for cliente in fila:
        cliente["posicao"] = posicao
        posicao += 1


def mostrar(cliente):
    return {
        "posicao": cliente["posicao"],
        "nome": cliente["nome"],
        "tipo": cliente["tipo"],
        "data_chegada": cliente["data_chegada"],
    }


@app.get("/fila")
async def listar_fila():
    resposta = []
    for cliente in fila:
        resposta.append(mostrar(cliente))
    return resposta


@app.get("/fila/{id}")
async def buscar_cliente(id: int):
    if id < 1 or id > len(fila):
        raise HTTPException(status_code=404, detail=f"Não existe ninguém na posição {id} da fila")
    return mostrar(fila[id - 1])


@app.post("/fila", status_code=201)
async def entrar_na_fila(novo: NovoCliente):
    nome = novo.nome.strip()
    if nome == "" or len(nome) > 20:
        raise HTTPException(status_code=422, detail="O nome é obrigatório e pode ter no máximo 20 caracteres")
    if novo.tipo != "N" and novo.tipo != "P":
        raise HTTPException(status_code=422, detail="O tipo de atendimento deve ser N ou P")

    cliente = {
        "posicao": 0,
        "nome": nome,
        "tipo": novo.tipo,
        "data_chegada": datetime.now(),
        "atendido": False,
    }

    if novo.tipo == "P":
        quantidade_p = 0
        for c in fila:
            if c["tipo"] == "P":
                quantidade_p += 1
        fila.insert(quantidade_p, cliente)
    else:
        fila.append(cliente)

    atualizar_posicoes()
    return cliente


@app.put("/fila")
async def chamar_proximo():
    if len(fila) == 0:
        return {"mensagem": "Não há ninguém na fila"}

    chamado = fila.pop(0)
    chamado["posicao"] = 0
    chamado["atendido"] = True
    atendidos.append(chamado)

    for cliente in fila:
        cliente["posicao"] -= 1

    return {"mensagem": f"Chamando {chamado['nome']} para o atendimento"}


@app.delete("/fila/{id}")
async def remover_cliente(id: int):
    if id < 1 or id > len(fila):
        raise HTTPException(status_code=404, detail=f"Não existe ninguém na posição {id} da fila")

    removido = fila.pop(id - 1)
    atualizar_posicoes()
    return {"mensagem": f"Cliente {removido['nome']} removido da fila"}
