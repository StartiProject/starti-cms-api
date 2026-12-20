# StartTI CMS API

Serviço em Python + FastAPI do StartTI que cuida do conteúdo e da camada de IA: fontes, embeddings, rascunhos
gerados com LLM e RAG, avaliações automáticas e publicação depois da revisão humana no CMS.

Faz parte da organização StartiProject. A visão do sistema inteiro, as specs e as decisões de arquitetura estão no
repositório `starti`.

## Rodar

Precisa do [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run starti-cms-api
```

A API sobe em http://localhost:5090, e a documentação interativa fica em http://localhost:5090/docs.

Com Docker:

```bash
docker compose up --build
```

## Verificar

```bash
uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest
```

## Stack

Python 3.13, FastAPI, Pydantic, uv, Ruff, mypy (strict) e pytest. A imagem Docker roda com usuário sem privilégios.
