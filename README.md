# PromptToProduct

Turn text prompts into 3D models, ready for manufacturing.

**Stack:** Rust (Axum) backend, Three.js frontend, Tripo3D API

## How It Works

1. Describe your product idea in plain text
2. AI generates a 3D model (via Tripo3D API - 300 free credits/month)
3. Preview, rotate, and inspect in browser
4. Download GLB or get manufacturing quote

## Quick Start

### 1. Get Tripo3D API Key

Sign up at [tripo3d.ai](https://www.tripo3d.ai/) → Dashboard → API Keys

### 2. Backend Setup (Rust)

```bash
cd backend

# Create .env file
cp .env.example .env
# Edit .env and add your TRIPO_API_KEY (starts with tsk_)

# Build and run
cargo build --release
cargo run
```

Server runs at http://localhost:8001

### 3. Frontend Setup

```bash
cd frontend
python3 -m http.server 3000
```

### 4. Open Browser

Go to http://localhost:3000

## Project Structure

```
prompt-to-product/
├── backend/                      # Rust/Axum API
│   ├── src/
│   │   ├── main.rs              # Routes & handlers
│   │   ├── tripo.rs             # Tripo3D API client (typed)
│   │   └── error.rs             # Error types
│   ├── Cargo.toml
│   └── .env.example
│
├── frontend/
│   └── index.html               # Three.js 3D viewer
│
├── research/                     # Self-improving loop
│   ├── JOURNAL.md               # Development log
│   ├── benchmark.py             # Test prompts systematically
│   ├── evaluate_quality.py      # Score generated models
│   ├── status.py                # Project overview
│   └── prompts/
│       └── prompt_templates.json
│
└── README.md
```

## Why Rust?

- **Type safety** - Catch errors at compile time, not runtime
- **Performance** - Native speed, low memory footprint
- **Maintainability** - Easier to verify AI-generated code correctness
- **No runtime errors** - If it compiles, it runs

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/generate` | POST | Start 3D generation |
| `/status/{task_id}` | GET | Check generation progress |
| `/models` | GET | List recent models |

## Development Loop

```
1. Write prompts → 2. Benchmark → 3. Evaluate → 4. Improve → Repeat
```

```bash
cd research
python benchmark.py basic      # Test prompts
python evaluate_quality.py     # Score outputs
python status.py               # Check progress
```

## Roadmap

- [x] Rust backend with Axum
- [x] Tripo3D API integration
- [x] Three.js 3D viewer
- [ ] Prompt engineering for better outputs
- [ ] Manufacturing quotes (Shapeways API)
- [ ] Stripe checkout
- [ ] User accounts
