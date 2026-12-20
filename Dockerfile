# Imagem da API do CMS. Build em dois estágios: o uv instala as dependências travadas no uv.lock
# e a imagem final leva só o ambiente pronto, rodando com usuário sem privilégios.
FROM python:3.13-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-dev --no-install-project
COPY src ./src
RUN uv sync --locked --no-dev --no-editable

FROM python:3.13-slim
RUN useradd --create-home --uid 10001 app
COPY --from=build --chown=app:app /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH" CMS_ENVIRONMENT=production
USER app
EXPOSE 8080
CMD ["uvicorn", "starti_cms_api.main:app", "--host", "0.0.0.0", "--port", "8080", "--proxy-headers"]
