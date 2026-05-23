# Crypto Conspiracy Theory Generator 🎭

AI-powered conspiracy theory generator for cryptocurrency. Generate creative, entertaining theories with predictions and evidence tracking.

## Features

- **AI-Powered Generation**: Uses OpenAI/Anthropic to generate creative conspiracy theories
- **Multiple Categories**: Satoshi, Illuminati, Aliens, Time-Travel, Simulation, Government, AI-Takeover, Quantum
- **Prediction Tracking**: Track predictions and their outcomes over time
- **Evidence System**: Attach evidence to theories with strength ratings
- **Mock Mode**: Works without API keys using pre-generated theories
- **RESTful API**: Full-featured API with 15+ endpoints
- **Statistics Dashboard**: Track theory counts, predictions, accuracy

## Quick Start

### 1. Setup

```bash
# Clone repository
git clone https://github.com/yournae/crypto-conspiracy-generator.git
cd crypto-conspiracy-generator

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -e .

# Copy environment template
cp .env.example .env

# Edit .env and add your API key (or use MOCK_MODE=true)
```

### 2. Run Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Server runs at: http://localhost:8000

### 3. Run Demo

```bash
python demo.py
```

## API Endpoints

### Conspiracy Generation
- `POST /conspiracies/generate` - Generate new conspiracy theory
- `GET /conspiracies` - List all conspiracies
- `GET /conspiracies/{id}` - Get conspiracy details
- `GET /conspiracies/category/{category}` - Get by category
- `GET /top-conspiracies` - Get top conspiracies by confidence

### Predictions
- `POST /conspiracies/{id}/predictions` - Add prediction
- `GET /conspiracies/{id}/predictions` - Get predictions
- `GET /predictions/pending` - Get pending predictions
- `PATCH /predictions/{id}/resolve` - Resolve prediction with outcome

### Evidence
- `POST /conspiracies/{id}/evidence` - Add evidence
- `GET /conspiracies/{id}/evidence` - Get evidence

### Statistics
- `GET /stats` - Get conspiracy statistics
- `GET /health` - Health check

## Usage Examples

### Generate Conspiracy

```bash
curl -X POST http://localhost:8000/conspiracies/generate \
  -H "Content-Type: application/json" \
  -d '{"category": "satoshi"}'
```

### List All Conspiracies

```bash
curl http://localhost:8000/conspiracies
```

### Get Conspiracy Details

```bash
curl http://localhost:8000/conspiracies/1
```

### Add Prediction

```bash
curl -X POST http://localhost:8000/conspiracies/1/predictions \
  -H "Content-Type: application/json" \
  -d '{
    "prediction": "Bitcoin will reach $1M by end of 2025",
    "target_date": "2025-Q4"
  }'
```

### Get Statistics

```bash
curl http://localhost:8000/stats
```

## Categories

- **satoshi**: Theories about Satoshi Nakamoto's identity
- **illuminati**: New World Order and control theories
- **aliens**: Extraterrestrial involvement in crypto
- **time-travel**: Time travelers and future tech
- **simulation**: We're living in a simulation theories
- **government**: Government conspiracy theories
- **ai-takeover**: AI controlling crypto markets
- **quantum**: Quantum computing and crypto

## Configuration

### AI Providers

```bash
# .env
AI_PROVIDER=openai  # or: anthropic
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
MOCK_MODE=false
```

### Mock Mode (No API Key)

```bash
# .env
MOCK_MODE=true
```

Uses pre-generated theories for testing without API costs.

## Development

### Run Tests

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
MOCK_MODE=true pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

### Code Quality

```bash
# Format code
black app/ tests/

# Lint
ruff check app/ tests/
```

## Tech Stack

- **Backend**: FastAPI + SQLAlchemy
- **AI**: OpenAI GPT / Anthropic Claude
- **Database**: SQLite (easily swappable to Postgres)
- **Testing**: pytest

## License

MIT

## Disclaimer

This is a satirical project for entertainment purposes. All conspiracy theories are AI-generated fiction. Do not make financial decisions based on these theories.
