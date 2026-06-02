# 🎭 Crypto Conspiracy Theory Generator

AI-powered crypto conspiracy theory generator with prediction tracking.

> Generate creative, satirical conspiracy theories about cryptocurrency — complete with predictions and evidence tracking.

## Quick Start

```bash
git clone https://github.com/yournae/crypto-conspiracy-generator.git
cd crypto-conspiracy-generator

python3 -m venv venv
source venv/bin/activate

pip install -e .
cp .env.example .env

# Edit .env — set MOCK_MODE=true (no API key needed)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000** — API ready.

## Deploy on VPS

**Direct:**
```bash
# Install
pip install -e .
export MOCK_MODE=true

# Run
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

**With systemd:**
```bash
sudo tee /etc/systemd/system/conspiracy.service << 'EOF'
[Unit]
Description=Crypto Conspiracy Generator
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/crypto-conspiracy-generator
Environment="MOCK_MODE=true"
ExecStart=/home/ubuntu/crypto-conspiracy-generator/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable conspiracy
sudo systemctl start conspiracy
```

## API Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/` | - | API info |
| GET | `/health` | - | Health check |
| POST | `/conspiracies/generate` | ✅ | Generate conspiracy theory |
| GET | `/conspiracies` | - | List all conspiracies |
| GET | `/conspiracies/{id}` | - | Get conspiracy details |
| GET | `/conspiracies/category/{cat}` | - | Filter by category |
| GET | `/top-conspiracies` | - | Top by confidence |
| POST | `/conspiracies/{id}/predictions` | ✅ | Add prediction |
| GET | `/conspiracies/{id}/predictions` | - | Get predictions |
| GET | `/predictions/pending` | - | Pending predictions |
| PATCH | `/predictions/{id}/resolve` | ✅ | Resolve prediction |
| POST | `/conspiracies/{id}/evidence` | ✅ | Add evidence |
| GET | `/conspiracies/{id}/evidence` | - | Get evidence |
| GET | `/stats` | - | Statistics |

**Auth:** Pass `X-API-Key: <key>` header. When `API_KEY` env var is empty, auth is disabled (dev mode).

## Usage

```bash
# Generate a conspiracy
curl -X POST http://localhost:8000/conspiracies/generate \
  -H "Content-Type: application/json" \
  -d '{"category": "satoshi"}'

# List all
curl http://localhost:8000/conspiracies

# Stats
curl http://localhost:8000/stats
```

## Categories

- `satoshi` — Satoshi Nakamoto identity theories
- `illuminati` — New World Order control
- `aliens` — Extraterrestrial crypto involvement
- `time-travel` — Future tech in blockchain
- `simulation` — We're living in a sim
- `government` — State surveillance via crypto
- `ai-takeover` — AI controlling markets
- `quantum` — Quantum computing threats

## Project Structure

```
crypto-conspiracy-generator/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app, routes, middleware
│   ├── agent.py          # AI generation (OpenAI/Anthropic/mock)
│   ├── auth.py           # API key authentication
│   ├── crud.py           # Database operations
│   ├── database.py       # SQLAlchemy models, DB setup
│   └── schemas.py        # Pydantic schemas
├── tests/
│   └── test_api.py       # API tests (mock mode)
├── demo.py               # Interactive demo script
├── .github/workflows/ci.yml
├── pyproject.toml
├── .env.example
└── README.md
```

## AI Providers

| Provider | Model | API Key |
|----------|-------|---------|
| OpenAI | gpt-3.5-turbo | `OPENAI_API_KEY` |
| Anthropic | claude-3-5-sonnet | `ANTHROPIC_API_KEY` |

Set `AI_PROVIDER=openai` or `AI_PROVIDER=anthropic` in `.env`.

## Development

```bash
pip install -e ".[dev]"
MOCK_MODE=true pytest tests/ -v
ruff check app/ tests/
```

## Security

- API key authentication (optional, via `API_KEY` env var)
- Rate limiting (60 req/min per IP)
- Input validation with length limits
- Security headers (X-Content-Type-Options, X-Frame-Options, etc.)
- CORS restricted to localhost origins

## Tech Stack

- **Backend:** FastAPI + SQLAlchemy + Pydantic v2
- **AI:** OpenAI GPT / Anthropic Claude
- **Database:** SQLite (swappable to Postgres)
- **Testing:** pytest
- **Linting:** ruff

## License

MIT

---

*⚠️ This is a satirical project for entertainment. All theories are AI-generated fiction. Not financial advice.*
