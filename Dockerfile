FROM python:3.13.12-slim-bookworm

# Atualizar pacotes e limpar após
RUN apt-get update && apt-get install -y libpq-dev gcc && rm -rf /var/lib/apt/lists/*

# Criar espaço de trabalho
WORKDIR /app

# Copiar arquivo de dependências python
COPY requirements.txt .

# Instalar dependências
RUN pip install --no-cache-dir -r requirements.txt

# Copiar restante do projeto
COPY . .
