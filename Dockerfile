FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY parser ./parser
COPY demo ./demo

CMD ["python", "-m", "parser", "--demo"]