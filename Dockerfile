FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml .
RUN pip install poetry && poetry install --no-dev

COPY . .

CMD ["poetry", "run", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]