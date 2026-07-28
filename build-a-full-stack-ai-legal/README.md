# Juris — AI that speaks legal

Juris analyzes PDF and DOCX contracts without an API key. Local privacy mode extracts document text, identifies common legal terms, flags risk wording, and answers questions by matching contract text. No uploaded content is sent to an external AI service.

## Run locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cd frontend && npm install && npm run build && cd ..
.venv/bin/uvicorn backend.main:app --host 0.0.0.0 --port 8080
```

Open `http://localhost:8080`.

## Docker / AWS App Runner

```bash
docker build -t juris .
docker run --rm -p 8080:8080 -e PORT=8080 juris
```

For AWS App Runner, deploy this Dockerfile and set service port to `8080`.

## API

- `GET /api/health` — health and current mode
- `POST /api/contracts` — multipart `file` upload, PDF/DOCX only, 15 MB maximum
- `POST /api/contracts/{contract_id}/analysis` — streamed local analysis
- `POST /api/chat` — streamed local contract text match; JSON: `contract_id`, `question`

Contract sessions are stored only in memory and reset when the server restarts. Juris is not legal advice.
