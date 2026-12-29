FROM node:22-alpine AS interface
WORKDIR /app
COPY interface/package*.json ./
RUN npm ci
COPY interface/ ./
RUN npm run build

FROM python:3.12-slim AS guide
WORKDIR /app
RUN pip install --no-cache-dir mkdocs-material==9.8.3
COPY mkdocs.yml ./
COPY docs/ docs/
RUN mkdocs build --strict

FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY pulse/ pulse/
RUN python -m pulse.langue
COPY donnees/Train.csv donnees/
COPY resultats/ resultats/
RUN python -m pulse.entrainer && rm modeles/vecteurs_*.npy
COPY --from=interface /app/dist interface/dist
COPY --from=guide /app/site site
RUN useradd --create-home visiteur
USER visiteur
CMD ["sh", "-c", "exec uvicorn pulse.api:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips '*'"]
