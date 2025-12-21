FROM python:3.12-slim

WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Instalar Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -
ENV PATH="/root/.local/bin:$PATH"

COPY pyproject.toml poetry.lock* ./

# CONFIGURACIÓN CLAVE: No crear virtualenv (instalar global)
RUN poetry config virtualenvs.create false

# Instalar dependencias
RUN poetry install --no-interaction --no-ansi --no-root

# Copiar código
COPY . .

EXPOSE 8000

# CAMBIO CLAVE: CMD directo sin poetry run
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]