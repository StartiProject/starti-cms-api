# StartTI CMS API: regras do repositório

Serviço em Python do StartTI, um orientador de carreira em tecnologia com IA. Ele cuida do conteúdo e de toda a
camada de IA: recebe as fontes, gera embeddings, escreve rascunhos com LLM e RAG, roda as avaliações (evals) e
publica o que foi aprovado. Uma pessoa revisa tudo no CMS antes de publicar (human-in-the-loop).

O sistema fica dividido em repositórios na organização StartiProject:

| Repositório | Papel |
|---|---|
| `starti-api` | API .NET principal: contas, diagnóstico, planos. Chama este serviço quando precisa de IA |
| `starti-cms-api` (este) | Python + FastAPI: conteúdo, curadoria e IA (RAG, geração, evals) |
| `starti-cms` | Front Angular do gestor: fila de revisão, publicação e painel de custos e qualidade (hoje no repositório `starti-web`) |
| `starti-app` | App do usuário em Expo (React Native + web), a criar |
| `starti` | Plataforma: specs, ADRs, Scrum, mapa dos fluxos e o compose do sistema inteiro |

Specs, ADRs e o processo ficam no repositório `starti`. O contrato com os outros serviços é o da API (OpenAPI em
`/docs`, fora de produção) e, quando houver, o dos eventos publicados no RabbitMQ.

## Estrutura

```
src/starti_cms_api/main.py      composição da aplicação: a única parte que conhece todas as camadas
src/starti_cms_api/config.py    configuração lida do ambiente (prefixo CMS_)
src/starti_cms_api/api/         routers finos e a validação do JWT (auth.py)
src/starti_cms_api/infrastructure/  SQLAlchemy (modelos e sessão) e o Alembic configurado pelo código
src/starti_cms_api/migrations/  scripts do Alembic, dentro do pacote para irem na imagem
tests/                          pytest com o TestClient e PostgreSQL real via Testcontainers (precisa de Docker)
```

Quando um caso de uso tiver regra de negócio, as camadas seguem a mesma regra da API .NET, cada uma num pacote:
`domain` ← `application` ← (`infrastructure`) ← `api`. Nunca o contrário. Pacote novo só entra com o primeiro
código que precisa dele.

## Regras

- **Autenticação (ADR 0016):** quem emite o JWT é a API .NET. Este serviço só valida (HS256, mesma chave em
  `CMS_JWT_SIGNING_KEY`, emissor e audiência `startti`). As rotas da curadoria exigem `role = curator`: sem token
  ou com token inválido, `401`; com outro perfil, `403`.
- **Banco:** próprio (`startti_cms`), nunca as tabelas da API. Toda mudança de modelo vem com migration do Alembic
  (veja "Migrations").
- **Router fino:** recebe a requisição, chama o caso de uso e devolve um modelo de resposta (`XxxResponse`, Pydantic).
- **Tipos em tudo:** `mypy --strict` no CI. Nada de `Any` sem justificar num comentário.
- **Sem avisos:** o Ruff e o pytest tratam aviso como erro. Não desligue regra sem justificar no `pyproject.toml`.
- **Segredos fora do git:** chaves de LLM, senhas e connection strings vêm de variáveis de ambiente (`CMS_*`).
  O `.env` local fica fora do git.
- **Dependências travadas:** toda dependência entra com `uv add`, e o `uv.lock` vai junto no commit.
- **IA com revisão humana:** nada gerado por LLM chega ao usuário sem aprovação no CMS.
- **Dados sensíveis:** token, chave e conteúdo de usuário nunca vão para log.
- **Sem dados de empregadores ou clientes.**
- **Fluxo alterado** atualiza o mapa dos fluxos (`docs/arquitetura/fluxos.md` no `starti`) na mesma tarefa.

## Como rodar

```bash
uv sync
uv run starti-cms-api            # http://localhost:5090, com recarga
docker compose up --build        # a imagem de produção em http://localhost:5090, com Postgres em :5433
```

## Migrations

```bash
# nova migration (com o banco local de pé); revise o arquivo gerado antes do commit
uv run python -c "from alembic import command; from starti_cms_api.infrastructure.migrations import alembic_config; \
  command.revision(alembic_config('postgresql+psycopg://startti:startti@localhost:5433/startti_cms'), autogenerate=True, message='descricao')"
```

No compose de desenvolvimento, `CMS_APPLY_MIGRATIONS_ON_STARTUP=true` aplica as migrations ao subir.

## Verificações (o CI roda as mesmas)

```bash
uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest
```

## Versão

`VERSION` e o `version` do `pyproject.toml` têm o mesmo número, e um teste confere isso. Quando `VERSION` muda na
`main`, o workflow cria a release e publica a imagem `ghcr.io/<organização>/starti-cms-api`.
