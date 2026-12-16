# API Fila de Atendimento

API REST feita com **FastAPI** para gerenciar uma fila de atendimento com prioridade. Quem chega
como **prioritário (P)** entra na frente dos clientes **normais (N)**, mantendo a ordem de chegada
entre os prioritários.

## Regras

- `nome`: obrigatório, até 20 caracteres (espaços nas pontas são removidos).
- `tipo`: `N` (normal) ou `P` (prioritário), em maiúsculas.
- Prioritários entram depois do último prioritário já na fila e antes de todos os normais.
- As posições começam em 1 e são recalculadas a cada entrada, chamada ou remoção.

## Endpoints

| Método | Rota | O que faz | Respostas |
|---|---|---|---|
| `GET` | `/fila` | Lista a fila na ordem de atendimento | 200 |
| `GET` | `/fila/{posicao}` | Mostra quem está numa posição | 200, 404 |
| `POST` | `/fila` | Coloca um cliente na fila | 201, 422 |
| `PUT` | `/fila` | Chama o próximo (remove o primeiro e o move para `atendidos`) | 200 |
| `DELETE` | `/fila/{posicao}` | Remove o cliente de uma posição | 200, 404 |

A documentação interativa (Swagger) fica em `http://127.0.0.1:8000/docs`.

### Exemplo

```bash
curl -X POST http://127.0.0.1:8000/fila -H "Content-Type: application/json" \
     -d '{"nome": "Ana", "tipo": "N"}'
curl -X POST http://127.0.0.1:8000/fila -H "Content-Type: application/json" \
     -d '{"nome": "Caio", "tipo": "P"}'
curl http://127.0.0.1:8000/fila      # Caio (posição 1), Ana (posição 2)
curl -X PUT http://127.0.0.1:8000/fila   # "Chamando Caio para o atendimento"
```

## Como rodar

```bash
python -m venv .venv && source .venv/bin/activate   # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

## Testes

```bash
pip install -r requirements-dev.txt
pytest
```

Os 20 testes cobrem a ordem de prioridade, a renumeração das posições, chamar o próximo, remover,
as validações de entrada (422) e as posições inexistentes (404).

## Limitações conhecidas

- **A fila fica em memória.** Reiniciar a aplicação, ou rodar mais de um processo, perde ou divide
  a fila. Para uso real seria preciso um banco (por exemplo PostgreSQL ou Redis).
- **Sem autenticação.**
- Chamar o próximo usa `PUT` por escolha do exercício; semanticamente `POST` seria mais comum em REST.
- A lista de atendidos existe só em memória e não tem endpoint para consulta.
- Com chegada constante de prioritários, os normais podem esperar indefinidamente (regra do enunciado).

## Tecnologias

Python · FastAPI · Pydantic · Uvicorn · pytest
